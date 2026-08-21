import { useNavigate } from "react-router-dom";
import api, { endpoints } from "../api/client";
import { ErrorMessage, LoadingMessage } from "../Components/PageState";
import { useAdminGuard } from "../hooks/useAdminGuard";
import { useApiList } from "../hooks/useApiList";

const AdminServices = () => {
  const navigate = useNavigate();
  const { isAdmin } = useAdminGuard();

  const {
    items: services,
    setItems: setServices,
    loading,
    error,
  } = useApiList(endpoints.services, {
    enabled: isAdmin,
    errorMessage: "Failed to load services",
  });

  const handleDelete = async (id) => {
    if (!window.confirm("Delete this service?")) return;

    try {
      await api.delete(endpoints.service(id));
      setServices((prev) => prev.filter((s) => s.id !== id));
    } catch {
      alert("Failed to delete service");
    }
  };

  if (loading) {
    return <LoadingMessage label="Loading services..." />;
  }

  if (error) {
    return <ErrorMessage message={error} />;
  }

  return (
    <div className="container mt-5">
      {/* HEADER */}
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h2 className="fw-bold">Admin Services</h2>

        <div className="d-flex gap-2">
          <button
            className="btn btn-secondary"
            onClick={() => navigate("/admin/dashboard")}
          >
            ← Back to Dashboard
          </button>

          <button
            className="btn btn-success"
            onClick={() => navigate("/admin/services/create")}
          >
            + Add Service
          </button>
        </div>
      </div>

      {/* TABLE */}
      {services.length === 0 ? (
        <p>No services available.</p>
      ) : (
        <div className="table-responsive">
          <table className="table table-bordered table-hover">
            <thead className="table-dark">
              <tr>
                <th>Title</th>
                <th>Type</th>
                <th>Price</th>
                <th>Duration</th>
                <th width="160">Actions</th>
              </tr>
            </thead>

            <tbody>
              {services.map((service) => (
                <tr key={service.id}>
                  <td>{service.title}</td>
                  <td>{service.type}</td>
                  <td>
                    {service.price} {service.currency}
                  </td>
                  <td>{service.duration}</td>
                  <td className="d-flex gap-2">
                    <button
                      className="btn btn-sm btn-primary"
                      onClick={() =>
                        navigate(`/admin/services/edit/${service.id}`)
                      }
                    >
                      Edit
                    </button>

                    <button
                      className="btn btn-sm btn-danger"
                      onClick={() => handleDelete(service.id)}
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default AdminServices;
