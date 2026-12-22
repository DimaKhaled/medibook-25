<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ include file="header.jspf" %>

<h1>My appointments</h1>

<c:if test="${param.done == 'cancelled'}">
  <div class="alert ok">Appointment #<c:out value="${param.id}"/> was cancelled. The slot is free again.
    <c:if test="${param.notification == 'FAILED'}">(The cancellation message could not be sent.)</c:if>
  </div>
</c:if>
<c:if test="${param.done == 'rescheduled'}">
  <div class="alert ok">Appointment #<c:out value="${param.id}"/> was moved to the new time.
    <c:if test="${param.notification == 'FAILED'}">(The message about the new time could not be sent.)</c:if>
  </div>
</c:if>

<div class="card">
  <strong><c:out value="${profile.name}"/></strong>
  <span class="muted">
    &middot; <c:out value="${profile.email}"/>
    &middot; Insurance: <c:choose><c:when test="${not empty profile.insurance_plan_code}"><c:out value="${profile.insurance_plan_code}"/></c:when><c:otherwise>none</c:otherwise></c:choose>
    &middot; Completed visits: <c:out value="${profile.completed_visits}"/>
  </span>
</div>

<c:choose>
  <c:when test="${empty appointments}">
    <p class="muted">You have no appointments yet. <a href="${pageContext.request.contextPath}/index">Book one</a>.</p>
  </c:when>
  <c:otherwise>
    <div class="card">
      <table class="list">
        <tr><th>#</th><th>Doctor</th><th>Date</th><th>Time</th><th>Reason</th><th>Status</th><th></th></tr>
        <c:forEach var="a" items="${appointments}">
          <tr>
            <td><c:out value="${a.appointment_id}"/></td>
            <td><c:out value="${a.doctor.name}"/><div class="muted">Room <c:out value="${a.doctor.room}"/></div></td>
            <td><c:out value="${a.slot.slot_date}"/></td>
            <td><c:out value="${a.slot.start_time}"/></td>
            <td><c:out value="${a.reason}"/></td>
            <td><span class="status ${a.status}"><c:out value="${a.status}"/></span></td>
            <td class="actions">
              <c:if test="${a.status == 'CONFIRMED'}">
                <a class="btn secondary small" href="${pageContext.request.contextPath}/reschedule?appointment_id=${a.appointment_id}">Reschedule</a>
                <form method="post" action="${pageContext.request.contextPath}/cancel"
                      onsubmit="return confirm('Cancel appointment #${a.appointment_id}?');">
                  <input type="hidden" name="appointment_id" value="${a.appointment_id}">
                  <button class="danger small" type="submit">Cancel</button>
                </form>
              </c:if>
            </td>
          </tr>
        </c:forEach>
      </table>
    </div>
  </c:otherwise>
</c:choose>

<%@ include file="footer.jspf" %>
