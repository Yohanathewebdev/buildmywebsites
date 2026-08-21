import { CURRENCIES, SERVICE_TYPES } from "../constants/service";

const ServiceForm = ({
  form,
  onChange,
  onSubmit,
  submitting,
  submitLabel,
  submittingLabel = "Saving...",
  extraActions,
}) => (
  <form onSubmit={onSubmit}>
    <div className="mb-3">
      <label className="form-label fw-bold">Title</label>
      <input
        type="text"
        name="title"
        className="form-control"
        value={form.title}
        onChange={onChange}
        required
      />
    </div>

    <div className="mb-3">
      <label className="form-label fw-bold">Type</label>
      <select
        name="type"
        className="form-select"
        value={form.type}
        onChange={onChange}
        required
      >
        <option value="">Select Service Type</option>
        {SERVICE_TYPES.map((type) => (
          <option key={type.value} value={type.value}>
            {type.label}
          </option>
        ))}
      </select>
    </div>

    <div className="mb-3">
      <label className="form-label fw-bold">Description</label>
      <textarea
        name="description"
        className="form-control"
        rows="3"
        value={form.description}
        onChange={onChange}
      />
    </div>

    <div className="row">
      <div className="col-md-4 mb-3">
        <label className="form-label fw-bold">Price</label>
        <input
          type="number"
          name="price"
          className="form-control"
          value={form.price}
          onChange={onChange}
          required
        />
      </div>

      <div className="col-md-4 mb-3">
        <label className="form-label fw-bold">Currency</label>
        <select
          name="currency"
          className="form-select"
          value={form.currency}
          onChange={onChange}
        >
          {CURRENCIES.map((currency) => (
            <option key={currency} value={currency}>
              {currency}
            </option>
          ))}
        </select>
      </div>

      <div className="col-md-4 mb-3">
        <label className="form-label fw-bold">Duration</label>
        <input
          type="text"
          name="duration"
          className="form-control"
          value={form.duration}
          onChange={onChange}
        />
      </div>
    </div>

    <div className="d-flex gap-3 mt-4">
      {extraActions}

      <button type="submit" className="btn btn-success" disabled={submitting}>
        {submitting ? submittingLabel : submitLabel}
      </button>
    </div>
  </form>
);

export default ServiceForm;
