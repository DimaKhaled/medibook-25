package medibook;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.util.*;

@WebServlet("/my-appointments")
public class MyAppointmentsServlet extends HttpServlet {

    @Override
    @SuppressWarnings("unchecked")
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {
        Long patientId = Views.patientId(req);
        if (patientId == null) {
            resp.sendRedirect(req.getContextPath() + "/login");
            return;
        }

        ApiClient.Result r = ApiClient.get(Config.PATIENT_URL + "/api/patients/" + patientId + "/appointments");
        Map<String, Object> profile = r.asMap();
        if (!r.isOk() || profile == null || !(profile.get("appointments") instanceof List)) {
            Views.error(req, resp, r);
            return;
        }

        Map<Object, Map<String, Object>> doctors = new HashMap<>();
        List<Map<String, Object>> rows = new ArrayList<>();
        for (Object o : (List<Object>) profile.get("appointments")) {
            Map<String, Object> a = new LinkedHashMap<>((Map<String, Object>) o);

            Object doctorId = a.get("doctor_id");
            if (!doctors.containsKey(doctorId)) {
                ApiClient.Result d = ApiClient.get(Config.DOCTOR_URL + "/api/doctors/" + Views.id(doctorId));
                if (d.isUnavailable() || d.getStatus() >= 500) { Views.error(req, resp, d); return; }
                doctors.put(doctorId, d.isOk() ? d.asMap() : null);
            }
            a.put("doctor", doctors.get(doctorId));

            ApiClient.Result s = ApiClient.get(Config.DOCTOR_URL + "/api/slots/" + Views.id(a.get("slot_id")));
            if (s.isUnavailable() || s.getStatus() >= 500) { Views.error(req, resp, s); return; }
            a.put("slot", s.isOk() ? s.asMap() : null);
            rows.add(a);
        }

        req.setAttribute("profile", profile);
        req.setAttribute("appointments", rows);
        Views.show(req, resp, "my-appointments");
    }
}
