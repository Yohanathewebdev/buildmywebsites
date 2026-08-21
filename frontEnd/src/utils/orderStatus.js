export const ORDER_STATUSES = [
  { value: "pending", label: "Pending", color: "warning" },
  { value: "in_progress", label: "In Progress", color: "info" },
  { value: "completed", label: "Completed", color: "success" },
];

export const statusColor = (status) =>
  ORDER_STATUSES.find((s) => s.value === status)?.color || "secondary";

export const statusLabel = (status) =>
  ORDER_STATUSES.find((s) => s.value === status)?.label ||
  String(status || "").replace("_", " ");

export const formatDate = (value) =>
  value ? new Date(value).toLocaleDateString() : "—";
