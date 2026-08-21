export const LoadingMessage = ({ label = "Loading..." }) => (
  <p className="text-center mt-5">{label}</p>
);

export const ErrorMessage = ({ message }) => (
  <p className="text-danger text-center mt-5">{message}</p>
);

export const Spinner = () => (
  <div className="d-flex justify-content-center align-items-center vh-100">
    <div className="spinner-border text-primary" role="status" />
  </div>
);
