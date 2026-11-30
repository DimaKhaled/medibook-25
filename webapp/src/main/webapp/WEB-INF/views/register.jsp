<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ include file="header.jspf" %>
<div class="card narrow">
  <h1>Create an account</h1>
  <c:if test="${not empty error}"><div class="alert error"><c:out value="${error}"/></div></c:if>
  <form method="post" action="${pageContext.request.contextPath}/register">
    <label for="name">Full name</label>
    <input id="name" name="name" required value="<c:out value='${param.name}'/>">
    <label for="email">Email</label>
    <input id="email" name="email" type="email" required value="<c:out value='${param.email}'/>">
    <label for="phone">Phone (11 digits, starts with 01)</label>
    <input id="phone" name="phone" required pattern="01[0-9]{9}" maxlength="11" value="<c:out value='${param.phone}'/>">
    <label for="password">Password (at least 6 characters)</label>
    <input id="password" name="password" type="password" required minlength="6">
    <label for="plan">Insurance plan</label>
    <select id="plan" name="insurance_plan_code">
      <option value="">None</option>
      <option value="BASIC" ${param.insurance_plan_code == 'BASIC' ? 'selected' : ''}>BASIC</option>
      <option value="GOLD"  ${param.insurance_plan_code == 'GOLD'  ? 'selected' : ''}>GOLD</option>
      <option value="STAFF" ${param.insurance_plan_code == 'STAFF' ? 'selected' : ''}>STAFF</option>
    </select>
    <button class="full" type="submit">Register</button>
  </form>
  <p class="muted">Already registered? <a href="${pageContext.request.contextPath}/login">Log in</a></p>
</div>
<%@ include file="footer.jspf" %>
