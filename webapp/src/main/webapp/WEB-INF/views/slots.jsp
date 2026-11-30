<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ include file="header.jspf" %>
<h1>Available slots</h1>
<div class="card">
  <h2 style="margin:0 0 4px"><c:out value="${doctor.name}"/></h2>
  <div class="muted"><c:out value="${doctor.specialty}"/> &middot; Room <c:out value="${doctor.room}"/> &middot;
    <fmt:formatNumber value="${doctor.consultation_fee}" minFractionDigits="2" maxFractionDigits="2"/> EGP</div>
</div>
<form class="filter" method="get" action="${pageContext.request.contextPath}/slots">
  <input type="hidden" name="doctor_id" value="${doctor.doctor_id}">
  <div><label for="date">Filter by date</label>
    <input id="date" type="date" name="date" value="<c:out value='${param.date}'/>"></div>
  <button type="submit">Filter</button>
</form>
<c:if test="${empty slotsByDate}"><p class="muted">No available slots.</p></c:if>
<c:forEach var="entry" items="${slotsByDate}">
  <div class="card">
    <strong><c:out value="${entry.key}"/></strong>
    <div class="times">
      <c:forEach var="slot" items="${entry.value}">
        <div class="time"><c:out value="${slot.start_time}"/>
          <button type="button" disabled title="Booking arrives in Phase 2">Book</button></div>
      </c:forEach>
    </div>
  </div>
</c:forEach>
<p><a href="${pageContext.request.contextPath}/index">&larr; Back to doctors</a></p>
<%@ include file="footer.jspf" %>
