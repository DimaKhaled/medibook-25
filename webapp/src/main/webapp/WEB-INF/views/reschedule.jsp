<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ include file="header.jspf" %>

<h1>Reschedule appointment #<c:out value="${appointment.appointment_id}"/></h1>

<div class="card">
  <h2 style="margin:0 0 4px"><c:out value="${doctor.name}"/></h2>
  <div class="muted"><c:out value="${doctor.specialty}"/> &middot; Room <c:out value="${doctor.room}"/></div>
  <p>Current time: <strong><c:out value="${currentSlot.slot_date}"/> <c:out value="${currentSlot.start_time}"/></strong></p>
  <p class="muted">Pick a new time with the same doctor. Your invoice stays the same.</p>
</div>

<c:if test="${empty slotsByDate}"><p class="muted">This doctor has no other free slots.</p></c:if>
<c:forEach var="entry" items="${slotsByDate}">
  <div class="card">
    <strong><c:out value="${entry.key}"/></strong>
    <div class="times">
      <c:forEach var="slot" items="${entry.value}">
        <div class="time">
          <c:out value="${slot.start_time}"/>
          <form method="post" action="${pageContext.request.contextPath}/reschedule">
            <input type="hidden" name="appointment_id" value="${appointment.appointment_id}">
            <input type="hidden" name="new_slot_id" value="${slot.slot_id}">
            <button type="submit">Move here</button>
          </form>
        </div>
      </c:forEach>
    </div>
  </div>
</c:forEach>

<p><a href="${pageContext.request.contextPath}/my-appointments">&larr; Back to my appointments</a></p>

<%@ include file="footer.jspf" %>
