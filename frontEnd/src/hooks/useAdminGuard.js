import { useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "./useAuth";

export const useAdminGuard = () => {
  const { user } = useAuth();
  const navigate = useNavigate();

  const isAdmin = Boolean(user?.token && user?.is_admin);

  useEffect(() => {
    if (isAdmin) return;
    navigate("/login", { replace: true });
  }, [isAdmin, navigate]);

  return { user, isAdmin };
};
