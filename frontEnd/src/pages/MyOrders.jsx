import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { endpoints } from "../api/client";
import { ErrorMessage, LoadingMessage } from "../Components/PageState";
import { useAuth } from "../hooks/useAuth";
import { useApiList } from "../hooks/useApiList";
import { formatDate, statusColor, statusLabel } from "../utils/orderStatus";
import OrderFeedbackForm from "./OrderFeedbackForm";
import "./MyOrders.css";

const MyOrders = () => {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [selectedOrder, setSelectedOrder] = useState(null);

  const isLoggedIn = Boolean(user?.token);
  const {
    items: orders,
    loading,
    error,
    reload,
  } = useApiList(endpoints.myOrders, {
    enabled: isLoggedIn,
    errorMessage: "Failed to load orders.",
  });

  if (loading) {
    return <LoadingMessage label="Loading orders..." />;
  }

  if (!isLoggedIn) {
    return <ErrorMessage message="You must be logged in to view your orders." />;
  }

  if (error) {
    return <ErrorMessage message={error} />;
  }

  return (
    <div className="container mt-5">
      {/* HEADER */}
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h2 className="fw-bold">My Orders</h2>
        <button
          className="btn btn-success"
          onClick={() => navigate("/darshboard")}
        >
          + Place New Order
        </button>


      </div>

      {/* FEEDBACK FORM */}
      {selectedOrder && (
        <OrderFeedbackForm
          order={selectedOrder}
          onClose={() => {
            setSelectedOrder(null);
            reload(); // refresh after feedback
          }}
        />
      )}

      {/* ORDERS TABLE */}
      {orders.length === 0 ? (
        <p>No orders found.</p>
      ) : (
        <div className="table-responsive">
          <table className="table table-bordered table-hover align-middle">
            <thead className="table-dark">
              <tr>
                <th>Service</th>
                <th>Status</th>
                <th>Phone</th>
                <th>Date</th>
                <th>Feedback</th>
              </tr>
            </thead>

            <tbody>
              {orders.map((order) => (
                <tr key={order.id}>
                  <td>{order.service?.title || "—"}</td>

                  <td>
                    <span className={`badge bg-${statusColor(order.status)}`}>
                      {statusLabel(order.status)}
                    </span>
                  </td>

                  <td>{order.contact_phone || "—"}</td>

                  <td>{formatDate(order.created_at)}</td>

                 
                  {/* FEEDBACK COLUMN */}
                  <td>
                    {order.feedback ? (
                      <span className="badge bg-success">
                        Rated {order.feedback.rating}/5
                      </span>
                    ) : order.status === "completed" ? (
                      <button
                        className="btn btn-sm btn-outline-success"
                        onClick={() => setSelectedOrder(order)}
                      >
                        Give Feedback
                      </button>
                    ) : (
                      "—"
                    )}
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

export default MyOrders;
