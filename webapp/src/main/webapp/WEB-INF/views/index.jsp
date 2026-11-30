<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ include file="header.jspf" %>
<h1>Our doctors</h1>
<form class="filter" method="get" action="${pageContext.request.contextPath}/index">
  <div>
    <label for="specialty">Specialty</label>
    <select id="specialty" name="specialty">
      <option value="">All specialties</option>
      <c:forEach var="s" items="${specialties}">
        <option value="<c:out value='${s}'/>" ${s == param.specialty ? 'selected' : ''}><c:out value="${s}"/></option>
      </c:forEach>
    </select>
  </div>
  <button type="submit">Filter</button>
</form>
<c:if test="${empty doctors}"><p class="muted">No doctors found.</p></c:if>
<c:forEach var="d" items="${doctors}">
  <div class="card doctor">
    <div>
      <h2><c:out value="${d.name}"/></h2>
      <div class="muted"><c:out value="${d.specialty}"/> &middot; Room <c:out value="${d.room}"/></div>
      <div>Consultation fee: <strong><fmt:formatNumber value="${d.consultation_fee}" minFractionDigits="2" maxFractionDigits="2"/> EGP</strong></div>
    </div>
    <a class="btn" href="${pageContext.request.contextPath}/slots?doctor_id=${d.doctor_id}">View slots</a>
  </div>
</c:forEach>
<%@ include file="footer.jspf" %>
