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

    private Views() {}
}
