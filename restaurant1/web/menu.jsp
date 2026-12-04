<%-- 
    Document   : add
    Created on : Jan 23, 2025, 11:30:51 AM
    Author     : IITS
--%>

<%@page import="java.sql.ResultSet"%>
<%@page import="java.sql.Statement"%>
<%@page import="java.sql.Connection"%>
<%@page import="database.DBConnect"%>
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
       
       <header>
        <nav>
            <div class="logo">
                <img src="ll.png" alt="Restaurant Logo">
                <span>Restaurant</span>
            </div>
            <ul class="nav-links">
                <li><a href="category.jsp" >Add category</a></li>
                <li><a href="menu.jsp" class="active">Menu</a></li>
                <li><a href="viewmenu.jsp">View Menu</a></li>
                <li><a href="vieworder.jsp">View Orders</a></li>
                <li><a href="logout">Logout</a></li>
            </ul>
        <div class="content">
             <form action="mendb" method="post">
       <div class="container">
            <label for="catid"><b>CATEGORY ID</b></label>
    <select name="catid" required>
        <option selected="true" disabled="true">Select Category</option>
        <%
    try{
        Class.forName("com.mysql.jdbc.Driver");
         DBConnect db=new DBConnect();
         Connection con=db.dbconnect();
         Statement stat=con.createStatement();
         ResultSet res=stat.executeQuery("SELECT * FROM `categary`");
         while(res.next())
         {
             String catid=res.getString("catid");
             String name=res.getString("name");
             out.println("<option value='"+catid+"'>"+name+"</option>");
         }
    }
    catch(Exception e)
    {
        
    }
    %>
    </select>
    <label for="name"><b> NAME</b></label>
    <input type="text" placeholder="Enter Name" name="name" required>
    <label for="price"><b>PRICE</b></label>
    <input type="tel" placeholder="Price" name="price" required>
    <label for="status"><b>STATUS</b></label>
    <input type="text" placeholder="Status" name="status" required>
    <button type="submit">ADD</button>
  </div>
        </form>
    </body>
   
</html>
