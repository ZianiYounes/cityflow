import { navigate, useLocation } from "react-router-dom";
import { useAuth } from "../lib/auth.jsx";

export default function Protected({ children }){
    const { token } = useAuth();
    const location  = useLocation();
    if(!token){
        return <Navigate to="/login" replace state={{ from: location}} />;
    }
        return children;
}