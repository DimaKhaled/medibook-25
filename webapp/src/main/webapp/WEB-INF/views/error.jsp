<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ include file="header.jspf" %>
<h1>Something went wrong</h1>
<div class="alert error"><c:out value="${message}"/></div>
<p><a class="btn" href="${pageContext.request.contextPath}/index">Back to doctors</a></p>
<%@ include file="footer.jspf" %>
