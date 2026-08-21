import { useCallback, useEffect, useState } from "react";
import api, { toList } from "../api/client";
import { getApiErrorMessage } from "../utils/apiError";

/**
 * Loads a list endpoint, normalizing paginated and plain-array responses and
 * tracking the loading / error state shared by every list page.
 */
export const useApiList = (path, { enabled = true, errorMessage } = {}) => {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(enabled);
  const [error, setError] = useState("");

  const reload = useCallback(async () => {
    if (!enabled) {
      setLoading(false);
      return;
    }

    setLoading(true);
    try {
      const res = await api.get(path);
      setItems(toList(res.data));
      setError("");
    } catch (err) {
      console.error(err);
      setError(errorMessage || getApiErrorMessage(err, "Failed to load data"));
    } finally {
      setLoading(false);
    }
  }, [path, enabled, errorMessage]);

  useEffect(() => {
    reload();
  }, [reload]);

  return { items, setItems, loading, error, reload };
};
