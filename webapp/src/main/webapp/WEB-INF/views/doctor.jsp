<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ include file="header.jspf" %>

<h1>Doctor dashboard</h1>

<c:if test="${param.done == 'completed'}">
  <div class="alert ok">Appointment #<c:out value="${param.id}"/> is marked completed.
    <c:if test="${param.notification == 'FAILED'}">(The message to the patient could not be sent.)</c:if>
  </div>
</c:if>

<form class="filter" method="get" action="${pageContext.request.contextPath}/doctor">
  <div>
    <label for="doctor_id">Doctor</label>
    <select id="doctor_id" name="doctor_id" required>
      <option value="">Choose a doctor</option>
      <c:forEach var="d" items="${doctors}">
        <option value="${d.doctor_id}" ${d.doctor_id == param.doctor_id ? 'selected' : ''}>
          <c:out value="${d.name}"/> (<c:out value="${d.specialty}"/>)
        </option>
      </c:forEach>
    </select>
  </div>
  <div>
    <label for="date">Date</label>
    <input id="date" type="date" name="date" required value="<c:out value='${param.date}'/>">
  </div>
  <button type="submit">Show</button>
</form>

<c:if test="${appointments != null}">
  <c:choose>
    <c:when test="${empty appointments}">
      <p class="muted">No appointments for this doctor on <c:out value="${param.date}"/>.</p>
    </c:when>
    <c:otherwise>
      <div class="card">
        <table class="list">
          <tr><th>Time</th><th>#</th><th>Patient</th><th>Reason</th><th>Status</th><th></th></tr>
          <c:forEach var="a" items="${appointments}">
            <tr>
              <td><c:out value="${a.slot.start_time}"/></td>
              <td><c:out value="${a.appointment_id}"/></td>
              <td><c:out value="${a.patient_name}"/></td>
              <td><c:out value="${a.reason}"/></td>
              <td><span class="status ${a.status}"><c:out value="${a.status}"/></span></td>
              <td class="actions">
                <c:if test="${a.status == 'CONFIRMED'}">
                  <form method="post" action="${pageContext.request.contextPath}/doctor">
                    <input type="hidden" name="appointment_id" value="${a.appointment_id}">
                    <input type="hidden" name="doctor_id" value="<c:out value='${param.doctor_id}'/>">
                    <input type="hidden" name="date" value="<c:out value='${param.date}'/>">
                    <button class="small" type="submit">Mark completed</button>
                  </form>
                </c:if>
              </td>
            </tr>
          </c:forEach>
        </table>
      </div>
    </c:otherwise>
  </c:choose>
</c:if>

<%@ include file="footer.jspf" %>
