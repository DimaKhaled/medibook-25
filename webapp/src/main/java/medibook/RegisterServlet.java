package medibook;

import com.google.gson.JsonObject;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.*;
import java.io.IOException;

@WebServlet("/register")
public class RegisterServlet extends HttpServlet {
    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        Views.show(req, resp, "register");
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        req.setCharacterEncoding("UTF-8");
        JsonObject body = new JsonObject();
        body.addProperty("name", req.getParameter("name"));
        body.addProperty("email", req.getParameter("email"));
        body.addProperty("phone", req.getParameter("phone"));
        body.addProperty("password", req.getParameter("password"));
        String plan = req.getParameter("insurance_plan_code");
        if (plan != null && !plan.isBlank()) body.addProperty("insurance_plan_code", plan);

        ApiClient.Result r = ApiClient.post(Config.PATIENT_URL + "/api/patients/register", body);
        if (r.getStatus() == 201 && !r.isUnavailable()) {
            resp.sendRedirect(req.getContextPath() + "/login?registered=1");
        } else if (r.isInputError()) {
            req.setAttribute("error", r.getErrorMessage());
            Views.show(req, resp, "register");
        } else {
            Views.error(req, resp, r);
        }
    }
}
