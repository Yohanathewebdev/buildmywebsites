import { useState } from "react";
import api, { endpoints } from "../api/client";
import { useApiList } from "../hooks/useApiList";

const ManageUsers = () => {
  const [searchTerm, setSearchTerm] = useState("");

  const { items: users, setItems: setUsers, loading } = useApiList(
    endpoints.users,
    { errorMessage: "Failed to load users" }
  );

  // Function to toggle the active status
  const toggleUserStatus = async (userId) => {
    try {
      const res = await api.patch(endpoints.toggleUser(userId), {});

      // Update local state immediately so the UI feels fast
      setUsers((prev) =>
        prev.map((u) =>
          u.id === userId ? { ...u, is_active: res.data.is_active } : u
        )
      );
    } catch {
      alert("Failed to update user status.");
    }
  };

  const filteredUsers = users.filter((u) =>
    u.full_name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
    u.email?.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="card border-0 shadow-sm p-4">
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h5 className="fw-bold mb-0">Manage Accounts</h5>
        <input
          type="text"
          className="form-control w-25"
          placeholder="Search by name or email..."
          onChange={(e) => setSearchTerm(e.target.value)}
        />
      </div>

      <div className="table-responsive">
        <table className="table align-middle">
          <thead className="table-light">
            <tr>
              <th>User</th>
              <th>Status</th>
              <th>Role</th>
              <th>Toggle Access</th>
              <th className="text-end">Actions</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan="5" className="text-center">Loading...</td></tr>
            ) : filteredUsers.map((u) => (
              <tr key={u.id} style={{ opacity: u.is_active ? 1 : 0.6 }}>
                <td>
                  <div className="fw-bold">{u.full_name}</div>
                  <div className="small text-muted">{u.email}</div>
                </td>
                <td>
                  {u.is_active ? (
                    <span className="badge bg-success-subtle text-success px-3">Active</span>
                  ) : (
                    <span className="badge bg-secondary-subtle text-secondary px-3">Suspended</span>
                  )}
                </td>
                <td>{u.is_admin ? "⭐ Admin" : "User"}</td>
                <td>
                  {/* Bootstrap Form Switch */}
                  <div className="form-check form-switch">
                    <input
                      className="form-check-input"
                      type="checkbox"
                      role="switch"
                      checked={u.is_active}
                      onChange={() => toggleUserStatus(u.id)}
                      style={{ cursor: "pointer" }}
                    />
                  </div>
                </td>
                <td className="text-end">
                  <button className="btn btn-sm btn-light border me-2">View Orders</button>
                  <button className="btn btn-sm btn-outline-danger">Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default ManageUsers;