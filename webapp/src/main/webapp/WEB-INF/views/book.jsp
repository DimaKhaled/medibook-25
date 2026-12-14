<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ include file="header.jspf" %>

<h1>Book an appointment</h1>

<div class="card">
  <h2><c:out value="${doctor.name}"/></h2>
  <p class="muted">
    <c:out value="${doctor.specialty}"/>
    &middot; Room <c:out value="${doctor.room}"/>
  </p>
  <p>Date: <strong><c:out value="${slot.slot_date}"/></strong>
     &nbsp; Time: <strong><c:out value="${slot.start_time}"/></strong></p>
</div>

<div class="card narrow">
  <h2>Price breakdown</h2>
  <table class="breakdown">
    <tr>
      <td>Consultation fee</td>
      <td class="amount"><fmt:formatNumber value="${quote.consultation_fee}" minFractionDigits="2" maxFractionDigits="2"/> EGP</td>
    </tr>
    <tr>
      <td>Loyalty discount</td>
      <td class="amount">- <fmt:formatNumber value="${quote.loyalty_discount}" minFractionDigits="2" maxFractionDigits="2"/> EGP</td>
    </tr>
    <tr>
      <td>Insurance covered
        (<c:choose><c:when test="${not empty quote.insurance_plan}"><c:out value="${quote.insurance_plan}"/></c:when><c:otherwise>no plan</c:otherwise></c:choose>)</td>
      <td class="amount">- <fmt:formatNumber value="${quote.insurance_covered}" minFractionDigits="2" maxFractionDigits="2"/> EGP</td>
    </tr>
    <tr>
      <td>Booking fee</td>
      <td class="amount">+ <fmt:formatNumber value="${quote.booking_fee}" minFractionDigits="2" maxFractionDigits="2"/> EGP</td>
    </tr>
    <tr class="total">
      <td>Total to pay</td>
      <td class="amount"><fmt:formatNumber value="${quote.total}" minFractionDigits="2" maxFractionDigits="2"/> EGP</td>
    </tr>
  </table>
</div>

<div class="card narrow">
  <h2>Appointment details</h2>
  <form method="post" action="${pageContext.request.contextPath}/book">
    <input type="hidden" name="doctor_id" value="<c:out value='${doctor.doctor_id}'/>">
    <input type="hidden" name="slot_id" value="<c:out value='${slot.slot_id}'/>">

    <label for="reason">Reason for your visit</label>
    <textarea id="reason" name="reason" rows="4" maxlength="255"
              placeholder="Describe why you want to visit the doctor..." required></textarea>

    <button class="full" type="submit">Confirm booking</button>
  </form>
</div>

<p>
  <a href="${pageContext.request.contextPath}/slots?doctor_id=${doctor.doctor_id}">
    &larr; Back to available slots
  </a>
</p>

<%@ include file="footer.jspf" %>
