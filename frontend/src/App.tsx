import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import LoginPage from "./epic1-auth/LoginPage";
import RegisterPage from "./epic1-auth/RegisterPage";
import ForgotPasswordPage from "./epic1-auth/ForgotPasswordPage";
import EmployerOnboardingPage from "./epic1-auth/EmployerOnboardingPage";
import WorkerOnboardingPage from "./epic1-auth/WorkerOnboardingPage";
import DashboardPage from "./DashboardPage";
import WorkerListPage from "./epic2-workers/WorkerListPage";
import AddWorkerPage from "./epic2-workers/AddWorkerPage";
import WorkerDetailPage from "./epic2-workers/WorkerDetailPage";
import AttendanceListPage from "./epic3-attendance/AttendanceListPage";
import MarkAttendancePage from "./epic3-attendance/MarkAttendancePage";
import AttendanceDetailPage from "./epic3-attendance/AttendanceDetailPage";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        <Route path="/onboarding/employer" element={<EmployerOnboardingPage />} />
        <Route path="/onboarding/worker" element={<WorkerOnboardingPage />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/workers" element={<WorkerListPage />} />
        <Route path="/workers/add" element={<AddWorkerPage />} />
        <Route path="/workers/:id" element={<WorkerDetailPage />} />
        <Route path="/attendance" element={<AttendanceListPage />} />
        <Route path="/attendance/mark" element={<MarkAttendancePage />} />
        <Route path="/attendance/:id" element={<AttendanceDetailPage />} />
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
