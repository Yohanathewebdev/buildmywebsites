import { useCallback, useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import api, { endpoints } from "../api/client";
import { LoadingMessage } from "../Components/PageState";
import ServiceForm from "../Components/ServiceForm";
import { EMPTY_SERVICE_FORM } from "../constants/service";
import { useAdminGuard } from "../hooks/useAdminGuard";
import { getApiErrorMessage } from "../utils/apiError";
import { fieldSetter } from "../utils/forms";

const AdminEditService = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { isAdmin } = useAdminGuard();

  const [form, setForm] = useState(EMPTY_SERVICE_FORM);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const fetchService = useCallback(async () => {
    try {
      const res = await api.get(endpoints.service(id));

      setForm({
        title: res.data.title || "",
        type: res.data.type || "",
        description: res.data.description || "",
        price: res.data.price || "",
        currency: res.data.currency || "USD",
        duration: res.data.duration || "",
      });
    } catch (err) {
      console.error(err);
      setError(getApiErrorMessage(err, "Failed to load service"));
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    if (!isAdmin) return;
    fetchService();
  }, [isAdmin, fetchService]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError("");

    try {
      await api.put(endpoints.service(id), form);
      navigate("/admin/services");
    } catch (err) {
      console.error(err);
      setError(getApiErrorMessage(err, "Failed to update service"));
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return <LoadingMessage label="Loading service..." />;
  }

  return (
    <div className="container mt-5" style={{ maxWidth: "700px" }}>
      <h2 className="fw-bold mb-4">Edit Service</h2>

      {error && <div className="alert alert-danger">{error}</div>}

      <ServiceForm
        form={form}
        onChange={fieldSetter(setForm)}
        onSubmit={handleSubmit}
        submitting={saving}
        submitLabel="Update Service"
        extraActions={
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => navigate("/admin/services")}
          >
            ← Back
          </button>
        }
      />
    </div>
  );
};

export default AdminEditService;
