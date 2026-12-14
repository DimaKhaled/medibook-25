<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ include file="header.jspf" %>

<h1>Booking confirmation</h1>

<div class="alert ok">Your appointment is confirmed.</div>

<div class="card">
  <h2>Appointment #<c:out value="${booking.appointment_id}"/></h2>
  <p>Status: <strong><c:out value="${booking.status}"/></strong></p>
  <p>Doctor: <strong><c:out value="${booking.doctor.name}"/></strong></p>
  <p>Room: <strong><c:out value="${booking.doctor.room}"/></strong></p>
  <p>Date: <strong><c:out value="${booking.slot.slot_date}"/></strong></p>
  <p>Time: <strong><c:out value="${booking.slot.start_time}"/></strong></p>
  <c:if test="${not empty reason}">
    <p>Reason: <c:out value="${reason}"/></p>
  </c:if>
</div>

<div class="card narrow">
  <h2>Amount</h2>
  <table class="breakdown">
    <tr>
      <td>Insurance covered</td>
      <td class="amount"><fmt:formatNumber value="${booking.invoice.insurance_covered}" minFractionDigits="2" maxFractionDigits="2"/> EGP</td>
    </tr>
    <tr>
      <td>Booking fee</td>
      <td class="amount"><fmt:formatNumber value="${booking.invoice.booking_fee}" minFractionDigits="2" maxFractionDigits="2"/> EGP</td>
    </tr>
    <tr class="total">
      <td>Total to pay</td>
      <td class="amount"><fmt:formatNumber value="${booking.invoice.total}" minFractionDigits="2" maxFractionDigits="2"/> EGP</td>
    </tr>
  </table>
</div>

<div class="card">
  <h2>Notification</h2>
  <c:choose>
    <c:when test="${booking.notification == 'SENT'}">
      <p>Confirmation sent by email and SMS.</p>
    </c:when>
    <c:otherwise>
      <p>Your booking is saved, but the confirmation message could not be sent (<c:out value="${booking.notification}"/>).</p>
    </c:otherwise>
  </c:choose>
</div>

<p><a href="${pageContext.request.contextPath}/index">Back to doctors</a></p>

<%@ include file="footer.jspf" %>
