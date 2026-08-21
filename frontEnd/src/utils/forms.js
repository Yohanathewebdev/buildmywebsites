/** Returns an onChange handler that keeps `name`-keyed form state in sync. */
export const fieldSetter = (setForm) => (e) =>
  setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }));
