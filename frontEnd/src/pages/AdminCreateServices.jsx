import { useState } from "react";
import { useNavigate } from "react-router-dom";
import api, { endpoints } from "../api/client";
import ServiceForm from "../Components/ServiceForm";
import { EMPTY_SERVICE_FORM } from "../constants/service";
import { useAdminGuard } from "../hooks/useAdminGuard";
import { getApiErrorMessage } from "../utils/apiError";
import { fieldSetter } from "../utils/forms";

const AdminCreateService = () => {
  const navigate = useNavigate();
  const { isAdmin } = useAdminGuard();

  const [form, setForm] = useState(EMPTY_SERVICE_FORM);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      await api.post(endpoints.services, form);
      navigate("/admin/services");
    } catch (err) {
      console.error(err);
      setError(getApiErrorMessage(err, "Failed to create service"));
    } finally {
      setLoading(false);
    }
  };

  if (!isAdmin) return null;

  return (
    <div className="container mt-5" style={{ maxWidth: "700px" }}>
      {/* HEADER */}
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h3 className="fw-bold mb-0">Add New Service</h3>
        <button
          className="btn btn-outline-secondary"
          onClick={() => navigate("/admin/dashboard")}
        >
          ← Back to Dashboard
        </button>
      </div>

      {error && <div className="alert alert-danger">{error}</div>}

      <ServiceForm
        form={form}
        onChange={fieldSetter(setForm)}
        onSubmit={handleSubmit}
        submitting={loading}
        submitLabel="Create Service"
      />
    </div>
  );
};

export default AdminCreateService;
