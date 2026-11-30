<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ include file="header.jspf" %>
<div class="card narrow">
  <h1>Log in</h1>
  <c:if test="${param.registered == '1'}"><div class="alert ok">Account created. Please log in.</div></c:if>
  <c:if test="${not empty error}"><div class="alert error"><c:out value="${error}"/></div></c:if>
  <form method="post" action="${pageContext.request.contextPath}/login">
    <label for="email">Email</label>
    <input id="email" name="email" type="email" required value="<c:out value='${param.email}'/>">
    <label for="password">Password</label>
    <input id="password" name="password" type="password" required>
    <button class="full" type="submit">Log in</button>
  </form>
  <p class="muted">New here? <a href="${pageContext.request.contextPath}/register">Create an account</a></p>
</div>
<%@ include file="footer.jspf" %>
