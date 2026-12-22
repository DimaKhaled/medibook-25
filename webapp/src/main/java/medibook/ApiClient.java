package medibook;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonSyntaxException;
import com.google.gson.ToNumberPolicy;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpRequest.BodyPublishers;
import java.net.http.HttpResponse;
import java.net.http.HttpResponse.BodyHandlers;
import java.time.Duration;
import java.util.Map;

public final class ApiClient {
    public static final String UNAVAILABLE_MESSAGE = "This service is temporarily unavailable, please try again";

    public static final Gson GSON = new GsonBuilder()
            .setObjectToNumberStrategy(ToNumberPolicy.LONG_OR_DOUBLE).create();

    private static final HttpClient CLIENT = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(Config.TIMEOUT_SECONDS)).build();

    public static final class Result {
        private final int status;
        private final Object json;
        private final boolean unavailable;

        Result(int status, Object json, boolean unavailable) {
            this.status = status;
            this.json = json;
            this.unavailable = unavailable;
        }
        public int getStatus() { return status; }
        public Object getJson() { return json; }
        public boolean isUnavailable() { return unavailable; }
        public boolean isOk() { return !unavailable && status >= 200 && status < 300; }
        public boolean isInputError() { return !unavailable && status >= 400 && status < 500; }

        @SuppressWarnings("unchecked")
        public Map<String, Object> asMap() { return json instanceof Map ? (Map<String, Object>) json : null; }

        @SuppressWarnings("unchecked")
        public String getErrorMessage() {
            if (unavailable)
                return UNAVAILABLE_MESSAGE;
            Map<String, Object> m = asMap();
            if (m != null && m.get("error") instanceof Map) {
                Object msg = ((Map<String, Object>) m.get("error")).get("message");
                if (msg != null)
                    return msg.toString();
            }
            if (status == 503)
                return UNAVAILABLE_MESSAGE;
            return "Unexpected response from the service (HTTP " + status + ")";
        }
    }

    public static Result get(String url)
    {
        return send("GET", url, null);
    }

    public static Result post(String url, Object body)
    {
        return send("POST", url, body);
    }

    public static Result put(String url, Object body)
    {
        return send("PUT", url, body);
    }

    public static Result send(String method, String url, Object body) {
        try {
            HttpRequest.Builder b = HttpRequest.newBuilder(URI.create(url))
                    .timeout(Duration.ofSeconds(Config.TIMEOUT_SECONDS + 2))
                    .header("Accept", "application/json");
            if (body != null) {
                b.header("Content-Type", "application/json").method(method, BodyPublishers.ofString(GSON.toJson(body)));
            }
            else {
                b.method(method, BodyPublishers.noBody());
            }
            HttpResponse<String> r = CLIENT.send(b.build(), BodyHandlers.ofString());
            Object json = null;
            try {
                json = GSON.fromJson(r.body(), Object.class);
            } catch (JsonSyntaxException ignored) {
            }
            return new Result(r.statusCode(), json, false);
        } catch (IOException e) {
            return new Result(503, null, true);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return new Result(503, null, true);
        }
    }

    private ApiClient() {}
}
