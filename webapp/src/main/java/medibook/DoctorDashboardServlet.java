package medibook;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.List;

@WebServlet("/doctor")
public class DoctorDashboardServlet extends HttpServlet {

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {
        ApiClient.Result doctors = ApiClient.get(Config.DOCTOR_URL + "/api/doctors");
        if (!doctors.isOk() || !(doctors.getJson() instanceof List)) { Views.error(req, resp, doctors); return; }
        req.setAttribute("doctors", doctors.getJson());

        String doctorId = req.getParameter("doctor_id");
        String date = req.getParameter("date");
        boolean picked = doctorId != null && !doctorId.isBlank() && date != null && !date.isBlank();
        if (picked) {
            if (!doctorId.matches("[0-9]{1,9}") || !date.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")) {
                Views.error(req, resp, "Please choose a doctor and a date.", 400);
                return;
            }
            ApiClient.Result r = ApiClient.get(Config.APPOINTMENT_URL + "/api/appointments?doctor_id=" + doctorId
                    + "&date=" + URLEncoder.encode(date, StandardCharsets.UTF_8));
            if (!r.isOk() || !(r.getJson() instanceof List)) { Views.error(req, resp, r); return; }
            req.setAttribute("appointments", r.getJson());
        }
        Views.show(req, resp, "doctor");
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {
        String appointmentId = req.getParameter("appointment_id");
        String doctorId = req.getParameter("doctor_id");
        String date = req.getParameter("date");
        if (appointmentId == null || !appointmentId.matches("[0-9]{1,9}")
                || doctorId == null || !doctorId.matches("[0-9]{1,9}")
                || date == null || !date.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")) {
            Views.error(req, resp, "Invalid appointment.", 400);
            return;
        }

        ApiClient.Result r = ApiClient.put(Config.APPOINTMENT_URL + "/api/appointments/" + appointmentId + "/complete", null);
        if (!r.isOk() || r.asMap() == null) {
            Views.error(req, resp, r);
            return;
        }
        resp.sendRedirect(req.getContextPath() + "/doctor?doctor_id=" + doctorId + "&date=" + date
                + "&done=completed&id=" + appointmentId + "&notification=" + r.asMap().get("notification"));
    }
}
