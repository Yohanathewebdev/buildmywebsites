const STORAGE_KEY = "user";

export const loadStoredUser = () => {
  const stored = localStorage.getItem(STORAGE_KEY);
  if (!stored) return null;

  try {
    return JSON.parse(stored);
  } catch (error) {
    console.error("Failed to parse stored user", error);
    localStorage.removeItem(STORAGE_KEY);
    return null;
  }
};

export const saveStoredUser = (user) => {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(user));
};

export const clearStoredUser = () => {
  localStorage.removeItem(STORAGE_KEY);
};

export const getStoredToken = () => loadStoredUser()?.token || null;
