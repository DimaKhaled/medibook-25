<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ include file="header.jspf" %>
<h1>Something went wrong</h1>
<div class="alert error">
  <c:choose>
    <c:when test="${not empty message}"><c:out value="${message}"/></c:when>
    <c:when test="${requestScope['jakarta.servlet.error.status_code'] == 404}">This page does not exist.</c:when>
    <c:otherwise>Something unexpected happened. Please try again.</c:otherwise>
  </c:choose>
</div>
<p>
  <a class="btn" href="${pageContext.request.contextPath}/index">Back to doctors</a>
  <c:if test="${not empty sessionScope.patientId}">
    <a class="btn secondary" href="${pageContext.request.contextPath}/my-appointments">My appointments</a>
  </c:if>
</p>
<%@ include file="footer.jspf" %>
