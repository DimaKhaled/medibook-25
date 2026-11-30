package medibook;

import java.io.InputStream;
import java.util.Properties;

public final class Config {
    private static final Properties P = new Properties();
    static {
        try (InputStream in = Config.class.getClassLoader().getResourceAsStream("config.properties")) {
            P.load(in);
        } catch (Exception e) {
            throw new ExceptionInInitializerError(e);
        }
    }
    public static final int TEAM_NUMBER = Integer.parseInt(P.getProperty("team.number").trim());
    public static final String CLINIC_NAME = "MediBook-" + TEAM_NUMBER;
    public static final String DOCTOR_URL = P.getProperty("doctor.url").trim();
    public static final String PATIENT_URL = P.getProperty("patient.url").trim();
    public static final String BILLING_URL = P.getProperty("billing.url").trim();
    public static final String APPOINTMENT_URL = P.getProperty("appointment.url").trim();
    public static final String NOTIFICATION_URL = P.getProperty("notification.url").trim();
    public static final int TIMEOUT_SECONDS = 3;

    private Config() {}
}
