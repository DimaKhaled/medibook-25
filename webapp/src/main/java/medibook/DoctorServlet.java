package medibook;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.net.URLEncoder;

import java.nio.charset.StandardCharsets;
import java.util.*;

@WebServlet("/index")
public class DoctorServlet extends HttpServlet {
    @Override
    @SuppressWarnings("unchecked")
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        String specialty = req.getParameter("specialty");
        boolean filtered = specialty != null && !specialty.isBlank();

        ApiClient.Result all = ApiClient.get(Config.DOCTOR_URL + "/api/doctors");
        if (!all.isOk() || !(all.getJson() instanceof List)) { Views.error(req, resp, all); return; }

        ApiClient.Result shown = all;
        if (filtered) {
            shown = ApiClient.get(Config.DOCTOR_URL + "/api/doctors?specialty="
                    + URLEncoder.encode(specialty, StandardCharsets.UTF_8));
            if (!shown.isOk() || !(shown.getJson() instanceof List)) { Views.error(req, resp, shown); return; }
        }

        Set<String> specialties = new TreeSet<>();
        for (Object o : (List<Object>) all.getJson())
            specialties.add(String.valueOf(((Map<String, Object>) o).get("specialty")));

        req.setAttribute("doctors", shown.getJson());
        req.setAttribute("specialties", specialties);
        Views.show(req, resp, "index");
    }
}
