from collections import defaultdict
from datetime import datetime, timezone, timedelta

import numpy as np
from sqlalchemy import func
from sqlalchemy.orm import Session

from epic1_core_data_models.core.exceptions import NotFound
from epic1_core_data_models.models.attendance import Shift
from epic1_core_data_models.models.grievance import Grievance
from epic1_core_data_models.models.site import Site
from epic1_core_data_models.models.worker import Worker, WorkerContractorLink

_MIN_TRAINING_DAYS = 7
_ATTRITION_FEATURE_DAYS = 30


def _linear_regression_fit(X: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, float]:
    ones = np.ones((X.shape[0], 1))
    Xb = np.hstack([ones, X])
    coeffs, _, _, _ = np.linalg.lstsq(Xb, y, rcond=None)
    intercept, weights = coeffs[0], coeffs[1:]
    y_pred = Xb @ coeffs
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r2 = float(1 - ss_res / ss_tot) if ss_tot > 0 else 0.0
    return weights, intercept, r2


def _logistic_regression_fit(
    X: np.ndarray, y: np.ndarray, lr: float = 0.1, epochs: int = 500,
) -> np.ndarray:
    n_features = X.shape[1]
    weights = np.zeros(n_features)
    for _ in range(epochs):
        z = X @ weights
        preds = 1 / (1 + np.exp(-np.clip(z, -30, 30)))
        gradient = X.T @ (preds - y) / len(y)
        weights -= lr * gradient
    return weights


def _standardize(X: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mean = X.mean(axis=0)
    std = X.std(axis=0)
    std[std == 0] = 1.0
    return (X - mean) / std, mean, std


class AnalyticsMLService:
    def __init__(self, db: Session):
        self.db = db

    def demand_forecast_ml(self, site_id: str, horizon_days: int = 7) -> dict:
        site = self.db.query(Site).filter(Site.id == site_id).first()
        if not site:
            raise NotFound("Site not found")

        lookback = 90
        cutoff = datetime.now(timezone.utc) - timedelta(days=lookback)
        shifts = (
            self.db.query(Shift)
            .filter(
                Shift.site_id == site_id,
                Shift.checkin_at.isnot(None),
                Shift.checkin_at >= cutoff,
            )
            .all()
        )

        daily_counts: dict[datetime.date, int] = defaultdict(int)
        daily_by_grade: dict[datetime.date, dict[str, int]] = defaultdict(
            lambda: defaultdict(int),
        )
        worker_ids = {s.worker_id for s in shifts}
        workers = {
            w.id: w.skill_grade or "unskilled"
            for w in self.db.query(Worker).filter(Worker.id.in_(worker_ids)).all()
        } if worker_ids else {}

        for shift in shifts:
            day = shift.checkin_at.date()
            daily_counts[day] += 1
            grade = workers.get(shift.worker_id, "unskilled")
            daily_by_grade[day][grade] += 1

        if len(daily_counts) < _MIN_TRAINING_DAYS:
            return self._heuristic_fallback(site_id, horizon_days, lookback, shifts)

        sorted_days = sorted(daily_counts.keys())
        X, y = [], []
        origin = sorted_days[0]
        for day in sorted_days:
            X.append([(day - origin).days, day.weekday()])
            y.append(daily_counts[day])

        X_arr = np.array(X, dtype=float)
        y_arr = np.array(y, dtype=float)
        weights, intercept, r2 = _linear_regression_fit(X_arr, y_arr)

        today = datetime.now(timezone.utc).date()
        forecasts = []
        for offset in range(horizon_days):
            target = today + timedelta(days=offset)
            features = np.array([[(target - origin).days, target.weekday()]])
            predicted_total = max(0, round(float(features @ weights + intercept)))

            grade_ratios = self._grade_ratios(daily_by_grade)
            recommended = {
                grade: max(0, round(predicted_total * ratio))
                for grade, ratio in grade_ratios.items()
            }
            if predicted_total > 0 and sum(recommended.values()) == 0:
                recommended = {"unskilled": predicted_total}

            forecasts.append({
                "date": target.isoformat(),
                "day_of_week": target.weekday(),
                "recommended_headcount": recommended,
                "total_recommended": predicted_total,
                "predicted_headcount": predicted_total,
            })

        return {
            "site_id": site_id,
            "horizon_days": horizon_days,
            "lookback_days": lookback,
            "model_type": "linear_regression",
            "model_metrics": {
                "r2_score": round(r2, 4),
                "training_days": len(sorted_days),
                "features": ["day_index", "day_of_week"],
            },
            "forecasts": forecasts,
        }

    def attrition_risk_ml(self, site_id: str | None = None) -> dict:
        link_q = self.db.query(WorkerContractorLink).filter(
            WorkerContractorLink.status == "active",
        )
        if site_id:
            link_q = link_q.filter(WorkerContractorLink.site_id == site_id)
        worker_ids = [link.worker_id for link in link_q.all()]

        if not worker_ids:
            return {
                "site_id": site_id,
                "model_type": "logistic_regression",
                "total_flagged": 0,
                "at_risk_workers": [],
                "model_metrics": {"training_samples": 0},
            }

        workers = {
            w.id: w
            for w in self.db.query(Worker).filter(Worker.id.in_(worker_ids)).all()
        }

        cutoff = datetime.now(timezone.utc) - timedelta(days=_ATTRITION_FEATURE_DAYS)
        shift_q = self.db.query(Shift).filter(
            Shift.worker_id.in_(worker_ids),
            Shift.checkin_at >= cutoff,
        )
        if site_id:
            shift_q = shift_q.filter(Shift.site_id == site_id)
        recent_shifts = shift_q.all()

        shifts_by_worker: dict[str, list] = defaultdict(list)
        for s in recent_shifts:
            shifts_by_worker[s.worker_id].append(s)

        grievance_counts = dict(
            self.db.query(Grievance.worker_id, func.count(Grievance.id))
            .filter(Grievance.worker_id.in_(worker_ids))
            .group_by(Grievance.worker_id)
            .all()
        )

        X_rows, y_rows, worker_index = [], [], []
        for worker_id in worker_ids:
            worker = workers.get(worker_id)
            if not worker:
                continue

            worker_shifts = shifts_by_worker.get(worker_id, [])
            attendance_days = len({
                s.checkin_at.date() for s in worker_shifts if s.checkin_at
            })
            attendance_rate = attendance_days / 22.0
            avg_hours = (
                sum(s.hours_worked or 0 for s in worker_shifts) / len(worker_shifts)
                if worker_shifts else 0.0
            )
            incomplete = sum(
                1 for s in worker_shifts if s.checkin_at and not s.checkout_at
            )
            tenure_days = (
                datetime.now(timezone.utc).date()
                - (worker.created_at.date() if worker.created_at else datetime.now(timezone.utc).date())
            ).days / 365.0
            grievances = grievance_counts.get(worker_id, 0)

            features = [
                attendance_rate,
                avg_hours / 10.0,
                incomplete,
                tenure_days,
                grievances,
            ]
            label = 1 if worker.status not in ("active",) else 0
            if label == 0 and (
                attendance_rate < 0.6 or grievances > 0 or incomplete > 2 or tenure_days < 0.08
            ):
                label = 1

            X_rows.append(features)
            y_rows.append(label)
            worker_index.append(worker_id)

        X_arr = np.array(X_rows, dtype=float)
        y_arr = np.array(y_rows, dtype=int)

        if len(X_arr) < 4 or len(set(y_arr)) < 2:
            from epic11_analytics.services.analytics import AnalyticsService
            fallback = AnalyticsService(self.db).attrition_risk(site_id=site_id)
            fallback["model_type"] = "heuristic_fallback"
            fallback["model_metrics"] = {"reason": "insufficient_training_data"}
            return fallback

        X_scaled, mean, std = _standardize(X_arr)
        weights = _logistic_regression_fit(X_scaled, y_arr.astype(float))
        z = X_scaled @ weights
        probabilities = 1 / (1 + np.exp(-np.clip(z, -30, 30)))

        feature_names = [
            "attendance_rate", "avg_hours", "incomplete_shifts", "tenure_years", "grievances",
        ]

        at_risk = []
        for idx, worker_id in enumerate(worker_index):
            prob = float(probabilities[idx])
            if prob < 0.35:
                continue

            worker = workers[worker_id]
            contributions = weights * X_scaled[idx]
            ranked = sorted(
                zip(feature_names, contributions),
                key=lambda x: abs(x[1]),
                reverse=True,
            )
            top_factors = [
                {
                    "factor": name,
                    "detail": f"ML contribution {contrib:.3f}",
                    "weight": int(min(100, abs(contrib) * 100)),
                }
                for name, contrib in ranked[:3]
            ]

            at_risk.append({
                "worker_id": worker_id,
                "worker_name": worker.full_name,
                "skill_grade": worker.skill_grade,
                "risk_score": int(round(prob * 100)),
                "ml_probability": round(prob, 4),
                "top_factors": top_factors,
            })

        at_risk.sort(key=lambda w: w["risk_score"], reverse=True)

        return {
            "site_id": site_id,
            "model_type": "logistic_regression",
            "total_flagged": len(at_risk),
            "at_risk_workers": at_risk,
            "model_metrics": {
                "training_samples": len(X_arr),
                "positive_rate": round(float(y_arr.mean()), 4),
                "features": feature_names,
            },
        }

    def _grade_ratios(self, daily_by_grade: dict) -> dict[str, float]:
        totals: dict[str, int] = defaultdict(int)
        for grades in daily_by_grade.values():
            for grade, count in grades.items():
                totals[grade] += count
        grand = sum(totals.values()) or 1
        return {grade: count / grand for grade, count in totals.items()}

    def _heuristic_fallback(
        self, site_id: str, horizon_days: int, lookback: int, shifts: list,
    ) -> dict:
        from epic11_analytics.services.analytics import AnalyticsService
        result = AnalyticsService(self.db).demand_forecast(site_id, horizon_days)
        result["model_type"] = "heuristic_fallback"
        result["model_metrics"] = {
            "reason": "insufficient_training_data",
            "training_days": len({s.checkin_at.date() for s in shifts if s.checkin_at}),
            "minimum_required": _MIN_TRAINING_DAYS,
        }
        result["lookback_days"] = lookback
        return result
