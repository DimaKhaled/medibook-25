package medibook;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.util.*;

@WebServlet("/reschedule")
public class RescheduleServlet extends HttpServlet {

    @Override
    @SuppressWarnings("unchecked")
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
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

        ApiClient.Result ar = ApiClient.get(Config.APPOINTMENT_URL + "/api/appointments/" + appointmentId);
        Map<String, Object> appointment = ar.asMap();
        if (!ar.isOk() || appointment == null) { Views.error(req, resp, ar); return; }
        if (!Views.belongsTo(appointment, patientId)) {
            Views.error(req, resp, "This appointment is not yours.", 403);
            return;
        }
        if (!"CONFIRMED".equals(appointment.get("status"))) {
            Views.error(req, resp, "Only a CONFIRMED appointment can be rescheduled.", 409);
            return;
        }

        String doctorId = Views.id(appointment.get("doctor_id"));
        ApiClient.Result doctor = ApiClient.get(Config.DOCTOR_URL + "/api/doctors/" + doctorId);
        if (!doctor.isOk()) { Views.error(req, resp, doctor); return; }
        ApiClient.Result current = ApiClient.get(Config.DOCTOR_URL + "/api/slots/" + Views.id(appointment.get("slot_id")));
        if (!current.isOk()) { Views.error(req, resp, current); return; }
        ApiClient.Result slots = ApiClient.get(Config.DOCTOR_URL + "/api/doctors/" + doctorId + "/slots");
        if (!slots.isOk() || !(slots.getJson() instanceof List)) { Views.error(req, resp, slots); return; }

        Map<String, List<Map<String, Object>>> byDate = new LinkedHashMap<>();
        for (Object o : (List<Object>) slots.getJson()) {
            Map<String, Object> slot = (Map<String, Object>) o;
            byDate.computeIfAbsent(String.valueOf(slot.get("slot_date")), k -> new ArrayList<>()).add(slot);
        }

        req.setAttribute("appointment", appointment);
        req.setAttribute("doctor", doctor.asMap());
        req.setAttribute("currentSlot", current.asMap());
        req.setAttribute("slotsByDate", byDate);
        Views.show(req, resp, "reschedule");
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {
        Long patientId = Views.patientId(req);
        if (patientId == null) {
            resp.sendRedirect(req.getContextPath() + "/login");
            return;
        }
        String appointmentId = req.getParameter("appointment_id");
        String newSlotId = req.getParameter("new_slot_id");
        if (appointmentId == null || !appointmentId.matches("[0-9]{1,9}")
                || newSlotId == null || !newSlotId.matches("[0-9]{1,9}")) {
            Views.error(req, resp, "Please choose a new slot.", 400);
            return;
        }

        ApiClient.Result own = ApiClient.get(Config.APPOINTMENT_URL + "/api/appointments/" + appointmentId);
        if (!own.isOk() || own.asMap() == null) { Views.error(req, resp, own); return; }
        if (!Views.belongsTo(own.asMap(), patientId)) {
            Views.error(req, resp, "This appointment is not yours.", 403);
            return;
        }

        Map<String, Object> body = new HashMap<>();
        body.put("new_slot_id", Long.parseLong(newSlotId));
        ApiClient.Result r = ApiClient.put(Config.APPOINTMENT_URL + "/api/appointments/" + appointmentId + "/reschedule", body);
        Map<String, Object> result = r.asMap();
        if (!r.isOk() || result == null) {
            Views.error(req, resp, r);
            return;
        }
        resp.sendRedirect(req.getContextPath() + "/my-appointments?done=rescheduled&id=" + appointmentId
                + "&notification=" + result.get("notification"));
    }
}
