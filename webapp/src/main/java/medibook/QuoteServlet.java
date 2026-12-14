package medibook;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

/**
 * Section 7: book.jsp is fed by QuoteServlet, which calls Billing "quote"
 * and shows the price breakdown before the patient confirms.
 */
@WebServlet("/quote")
public class QuoteServlet extends HttpServlet {

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {

        HttpSession session = req.getSession(false);
        Object patientIdObject = session == null ? null : session.getAttribute("patientId");
        if (patientIdObject == null) {
            resp.sendRedirect(req.getContextPath() + "/login");
            return;
        }
        long patientId = ((Number) patientIdObject).longValue();

        String doctorId = req.getParameter("doctor_id");
        String slotId = req.getParameter("slot_id");
        if (doctorId == null || !doctorId.matches("[0-9]{1,9}")
                || slotId == null || !slotId.matches("[0-9]{1,9}")) {
            Views.error(req, resp, "Invalid doctor or slot.", 400);
            return;
        }

        // booking summary: the doctor and the chosen slot (Doctor & Schedule Service)
        ApiClient.Result doctorResult = ApiClient.get(Config.DOCTOR_URL + "/api/doctors/" + doctorId);
        if (!doctorResult.isOk()) {
            Views.error(req, resp, doctorResult);
            return;
        }
        ApiClient.Result slotResult = ApiClient.get(Config.DOCTOR_URL + "/api/slots/" + slotId);
        if (!slotResult.isOk()) {
            Views.error(req, resp, slotResult);
            return;
        }
        Map<String, Object> doctor = doctorResult.asMap();
        Map<String, Object> slot = slotResult.asMap();

        if (doctor == null || slot == null
                || !(slot.get("doctor_id") instanceof Number)
                || ((Number) slot.get("doctor_id")).longValue() != Long.parseLong(doctorId)) {
            Views.error(req, resp, "This slot does not belong to the selected doctor.", 400);
            return;
        }
        if (!"AVAILABLE".equals(slot.get("status"))) {
            Views.error(req, resp, "This slot is no longer available. Please choose another one.", 409);
            return;
        }

        // the price breakdown (Billing Service); nothing is saved by a quote
        Map<String, Object> quoteBody = new HashMap<>();
        quoteBody.put("patient_id", patientId);
        quoteBody.put("doctor_id", Long.parseLong(doctorId));
        ApiClient.Result quoteResult = ApiClient.post(Config.BILLING_URL + "/api/billing/quote", quoteBody);
        if (!quoteResult.isOk() || quoteResult.asMap() == null) {
            Views.error(req, resp, quoteResult);
            return;
        }

        req.setAttribute("doctor", doctor);
        req.setAttribute("slot", slot);
        req.setAttribute("quote", quoteResult.asMap());
        Views.show(req, resp, "book");
    }
}
