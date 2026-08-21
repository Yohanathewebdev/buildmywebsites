import { useCallback, useState } from "react";
import { UserContext } from "./hooks/useAuth";
import {
  clearStoredUser,
  loadStoredUser,
  saveStoredUser,
} from "./utils/authStorage";

export const UserProvider = ({ children }) => {
  const [user, setUser] = useState(loadStoredUser);

  const login = useCallback((userData) => {
    setUser(userData);
    saveStoredUser(userData);
  }, []);

  const logout = useCallback(() => {
    setUser(null);
    clearStoredUser();
  }, []);

  return (
    <UserContext.Provider value={{ user, setUser, login, logout }}>
      {children}
    </UserContext.Provider>
  );
};
