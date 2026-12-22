package medibook;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.util.Map;

@WebServlet("/cancel")
public class CancelServlet extends HttpServlet {

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {
        Long patientId = Views.patientId(req);
        if (patientId == null) {
            resp.sendRedirect(req.getContextPath() + "/login");
            return;
        }
        String appointmentId = req.getParameter("appointment_id");
        if (appointmentId == null || !appointmentId.matches("[0-9]{1,9}")) {
            Views.error(req, resp, "Invalid appointment.", 400);
            return;
        }

        ApiClient.Result own = ApiClient.get(Config.APPOINTMENT_URL + "/api/appointments/" + appointmentId);
        if (!own.isOk() || own.asMap() == null) { Views.error(req, resp, own); return; }
        if (!Views.belongsTo(own.asMap(), patientId)) {
            Views.error(req, resp, "This appointment is not yours.", 403);
            return;
        }

        ApiClient.Result r = ApiClient.put(Config.APPOINTMENT_URL + "/api/appointments/" + appointmentId + "/cancel", null);
        Map<String, Object> body = r.asMap();
        if (!r.isOk() || body == null) {
            Views.error(req, resp, r);
            return;
        }
        resp.sendRedirect(req.getContextPath() + "/my-appointments?done=cancelled&id=" + appointmentId
                + "&notification=" + body.get("notification"));
    }
}
