<%-- 
    Document   : add
    Created on : Jan 23, 2025, 11:30:51 AM
    Author     : IITS
--%>

<%@page contentType="text/html" pageEncoding="UTF-8"%>
<%
    String phno=null;
    try{
         HttpSession hs=request.getSession();
              phno=hs.getAttribute("uname").toString();
               String psw=hs.getAttribute("psw").toString();
               if(phno.equals("")||phno.equals(null)||psw.equals("")||psw.equals(null))
               {
                    out.println("<META http-equiv='refresh' content='0; logout'>");
               }
    }
    catch(Exception e)
    {
          out.println("<META http-equiv='refresh' content='0;admin.html'>");
              
    }
  %>
<!DOCTYPE html>
<html>
    <head>
        <title>Test Web</title>
        <meta charset="UTF-8">
        <link href="style.css" rel="stylesheet"/>
    </head>
    <body>
       
       <nav>
            <div class="logo">
                <img src="ll.png" alt="Restaurant Logo">
                <span>Restaurant</span>
            </div>
            <ul class="nav-links">
                <li><a href="index.html" class="active">Add category</a></li>
                <li><a href="menu.jsp">Menu</a></li>
                <li><a href="viewmenu.jsp">View Menu</a></li>
                <li><a href="vieworder.jsp">View Orders</a></li>
                <li><a href="logout">Logout</a></li>
            </ul>
        <div class="content">
             <form action="adddb" method="post">
       <div class="container">
    

    <label for="name"><b> NAME</b></label>
    <input type="text" placeholder="Enter name" name="name" required>
        
    <button type="submit">ADD</button>
  </div>
        </form>
    </body>
   
</html>
