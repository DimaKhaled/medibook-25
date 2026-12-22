package medibook;

import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;

public final class Views {
    public static void show(HttpServletRequest req, HttpServletResponse resp, String view)
            throws ServletException, IOException {
        req.setAttribute("clinicName", Config.CLINIC_NAME);
        req.getRequestDispatcher("/WEB-INF/views/" + view + ".jsp").forward(req, resp);
    }

    public static void error(HttpServletRequest req, HttpServletResponse resp, ApiClient.Result r)
            throws ServletException, IOException {
        error(req, resp, r.getErrorMessage(), r.isUnavailable() ? 503 : r.getStatus());
    }

    public static void error(HttpServletRequest req, HttpServletResponse resp, String message, int status)
            throws ServletException, IOException {
        req.setAttribute("message", message);
        resp.setStatus(status);
        show(req, resp, "error");
    }

    public static Long patientId(HttpServletRequest req) {
        jakarta.servlet.http.HttpSession s = req.getSession(false);
        Object id = s == null ? null : s.getAttribute("patientId");
        return id instanceof Number ? ((Number) id).longValue() : null;
    }

    public static boolean belongsTo(java.util.Map<String, Object> appointment, long patientId) {
        Object owner = appointment.get("patient_id");
        return owner instanceof Number && ((Number) owner).longValue() == patientId;
    }

    public static String id(Object value) {
        return value instanceof Number ? String.valueOf(((Number) value).longValue()) : String.valueOf(value);
    }

    private Views() {}
}
