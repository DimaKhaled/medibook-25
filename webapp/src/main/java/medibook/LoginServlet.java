package medibook;

import com.google.gson.JsonObject;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.util.Map;

@WebServlet("/login")
public class LoginServlet extends HttpServlet {
    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        Views.show(req, resp, "login");
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        req.setCharacterEncoding("UTF-8");
        JsonObject body = new JsonObject();
        body.addProperty("email", req.getParameter("email"));
        body.addProperty("password", req.getParameter("password"));

        ApiClient.Result r = ApiClient.post(Config.PATIENT_URL + "/api/patients/login", body);
        Map<String, Object> data = r.asMap();
        if (r.isOk() && data != null && data.get("patient_id") instanceof Number) {
            req.getSession(true);
            req.changeSessionId();
            HttpSession s = req.getSession();
            s.setAttribute("patientId", ((Number) data.get("patient_id")).longValue());
            s.setAttribute("patientName", String.valueOf(data.get("name")));
            resp.sendRedirect(req.getContextPath() + "/index");
        } else if (r.isInputError()) {
            req.setAttribute("error", r.getErrorMessage());
            Views.show(req, resp, "login");
        } else {
            Views.error(req, resp, r);
        }
    }
}
