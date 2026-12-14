package medibook;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;

/**
 * Section 7: BookServlet calls the Appointment Service "book" and nothing else.
 * The Appointment Service coordinates Patient, Doctor, Billing and Notification.
 */
@WebServlet("/book")
public class BookServlet extends HttpServlet {

    /** Old address of the booking page: the booking page is now fed by /quote. */
    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {
        String doctorId = req.getParameter("doctor_id");
        String slotId = req.getParameter("slot_id");
        if (doctorId == null || slotId == null) {
            Views.error(req, resp, "Invalid doctor or slot.", 400);
            return;
        }
        resp.sendRedirect(req.getContextPath() + "/quote?doctor_id="
                + URLEncoder.encode(doctorId, StandardCharsets.UTF_8)
                + "&slot_id=" + URLEncoder.encode(slotId, StandardCharsets.UTF_8));
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {

        req.setCharacterEncoding("UTF-8");

        HttpSession session = req.getSession(false);
        Object patientIdObject = session == null ? null : session.getAttribute("patientId");
        if (patientIdObject == null) {
            resp.sendRedirect(req.getContextPath() + "/login");
            return;
        }
        long patientId = ((Number) patientIdObject).longValue();

        String doctorId = req.getParameter("doctor_id");
        String slotId = req.getParameter("slot_id");
        String reason = req.getParameter("reason");

        if (doctorId == null || !doctorId.matches("[0-9]{1,9}")
                || slotId == null || !slotId.matches("[0-9]{1,9}")
                || reason == null || reason.trim().isEmpty() || reason.trim().length() > 255) {
            Views.error(req, resp, "Please choose a slot and enter a reason (up to 255 characters).", 400);
            return;
        }

        Map<String, Object> body = new HashMap<>();
        body.put("patient_id", patientId);
        body.put("doctor_id", Long.parseLong(doctorId));
        body.put("slot_id", Long.parseLong(slotId));
        body.put("reason", reason.trim());

        ApiClient.Result result = ApiClient.post(Config.APPOINTMENT_URL + "/api/appointments/book", body);

        // 4xx / 5xx or service down: friendly message from the service, never a stack trace
        if (!result.isOk() || result.asMap() == null) {
            Views.error(req, resp, result);
            return;
        }

        req.setAttribute("booking", result.asMap());
        req.setAttribute("reason", reason.trim());
        Views.show(req, resp, "confirmation");
    }
}
