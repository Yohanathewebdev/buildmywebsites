import { useNavigate } from "react-router-dom";
import api, { endpoints } from "../api/client";
import { ErrorMessage, LoadingMessage } from "../Components/PageState";
import { useAdminGuard } from "../hooks/useAdminGuard";
import { useApiList } from "../hooks/useApiList";
import {
  ORDER_STATUSES,
  formatDate,
  statusColor,
  statusLabel,
} from "../utils/orderStatus";

const AdminOrders = () => {
  const navigate = useNavigate();
  const { isAdmin } = useAdminGuard();

  const {
    items: orders,
    setItems: setOrders,
    loading,
    error,
  } = useApiList(endpoints.orders, {
    enabled: isAdmin,
    errorMessage: "Failed to load orders",
  });

  // 🔹 Update order status
  const updateStatus = async (orderId, newStatus) => {
    try {
      await api.patch(endpoints.order(orderId), { status: newStatus });

      // Update UI instantly
      setOrders((prev) =>
        prev.map((o) =>
          o.id === orderId ? { ...o, status: newStatus } : o
        )
      );
    } catch {
      alert("Failed to update order status");
    }
  };

  if (loading) {
    return <LoadingMessage label="Loading orders..." />;
  }

  if (error) {
    return <ErrorMessage message={error} />;
  }

  return (
    <div className="container mt-5">

      {/* HEADER */}
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h2 className="fw-bold mb-0">Admin Orders</h2>
        <button
          className="btn btn-outline-secondary"
          onClick={() => navigate("/admin/dashboard")}
        >
          ← Back to Dashboard
        </button>
      </div>

      {orders.length === 0 ? (
        <p>No orders found.</p>
      ) : (
        <div className="table-responsive">
          <table className="table table-bordered table-hover">
            <thead className="table-dark">
              <tr>
                <th>User</th>
                <th>Service</th>
                <th>Phone</th>
                <th>Status</th>
                <th>Date</th>
                <th>Document</th>
                <th>Email</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>
              {orders.map((order) => (
                <tr key={order.id}>
                  <td>{order.user?.full_name || "—"}</td>
                  <td>{order.service?.title || "—"}</td>
                  <td>{order.contact_phone || "—"}</td>

                  <td>
                    <span className={`badge bg-${statusColor(order.status)}`}>
                      {statusLabel(order.status)}
                    </span>
                  </td>

                  <td>{formatDate(order.created_at)}</td>

                  <td>
                    {order.document ? (
                      <a
                        href={order.document}
                        target="_blank"
                        rel="noreferrer"
                        className="btn btn-sm btn-outline-primary"
                      >
                        View
                      </a>
                    ) : (
                      "—"
                    )}
                  </td>

                  <td>{order.user?.email || "—"}</td>

                  <td>
                    <select
                      className="form-select form-select-sm"
                      value={order.status}
                      onChange={(e) =>
                        updateStatus(order.id, e.target.value)
                      }
                    >
                      {ORDER_STATUSES.map((status) => (
                        <option key={status.value} value={status.value}>
                          {status.label}
                        </option>
                      ))}
                    </select>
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

export default AdminOrders;
