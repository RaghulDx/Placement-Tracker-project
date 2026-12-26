import { Routes, Route } from "react-router-dom";
import Navbar from "./components/Navbar";
import Home from "./pages/Home";
import CompanyPage from "./pages/CompanyPage";
import Login from "./pages/Login";
import Register from "./pages/Register";
import AdminModeration from "./pages/AdminModeration";

export default function App() {
  return (
    <>
      <Navbar />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/company/:slug" element={<CompanyPage />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/admin" element={<AdminModeration />} />
      </Routes>
    </>
  );
}
