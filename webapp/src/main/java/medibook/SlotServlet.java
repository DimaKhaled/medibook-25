package medibook;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.*;

@WebServlet("/slots")
public class SlotServlet extends HttpServlet {
    @Override
    @SuppressWarnings("unchecked")
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        String doctorId = req.getParameter("doctor_id");
        if (doctorId == null || !doctorId.matches("[0-9]{1,9}")) {
            Views.error(req, resp, "Please choose a doctor first.", 400);
            return;
        }
        ApiClient.Result doctor = ApiClient.get(Config.DOCTOR_URL + "/api/doctors/" + doctorId);
        if (!doctor.isOk()) { Views.error(req, resp, doctor); return; }

        String date = req.getParameter("date");
        String url = Config.DOCTOR_URL + "/api/doctors/" + doctorId + "/slots";
        if (date != null && !date.isBlank()) url += "?date=" + URLEncoder.encode(date, StandardCharsets.UTF_8);
        ApiClient.Result slots = ApiClient.get(url);
        if (!slots.isOk() || !(slots.getJson() instanceof List)) { Views.error(req, resp, slots); return; }

        Map<String, List<Map<String, Object>>> byDate = new LinkedHashMap<>();
        for (Object o : (List<Object>) slots.getJson()) {
            Map<String, Object> slot = (Map<String, Object>) o;
            byDate.computeIfAbsent(String.valueOf(slot.get("slot_date")), k -> new ArrayList<>()).add(slot);
        }
        req.setAttribute("doctor", doctor.asMap());
        req.setAttribute("slotsByDate", byDate);
        Views.show(req, resp, "slots");
    }
}
