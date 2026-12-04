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
                <li><a href="index.html" >Add category</a></li>
                <li><a href="menu.jsp">Menu</a></li>
                <li><a href="viewmenu.jsp" class="active">View Menu</a></li>
                <li><a href="vieworder.jsp">View Orders</a></li>
                <li><a href="logout">Logout</a></li>
            </ul>
        </nav>
        <%
           String id=request.getParameter("menid");
            String catid=null;
            String name=null;
            String price=null;
            String status=null;
            //out.println("SELECT * FROM `menu` where menid="+id+";");
            try{
              Class.forName("com.mysql.jdbc.Driver");
                     DBConnect db=new DBConnect();
                     Connection con=db.dbconnect();
                     Statement stat=con.createStatement();
                     ResultSet res=stat.executeQuery("SELECT * FROM `menu` where menid="+id+";");
         
          while(res.next())
          {
             catid=res.getString("catid");
             name=res.getString("name");
             price=res.getString("price");
             status=res.getString("status"); 
          }
    }
            
    catch(Exception e)
    {
        out.println(e);
    }
            %>
        
        <div class="content">
             <form action='editdb?menid=<% out.println(id);%>' method="post">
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
             String ccatid=res.getString("catid");
             String cname=res.getString("name");
             out.println("<option value='"+ccatid+"'>"+cname+"</option>");
         }
    }
    catch(Exception e)
    {
        
    }
    %>
    <label for="name"><b>name</b></label>
    <input type="text" placeholder="Enter Name" value='<% out.println(name);%>' name="name" required>
    <label for="price"><b>Price</b></label>
    <input type="tel" placeholder="Enter heading" value='<% out.println(price);%>' name="price" required>
    <label for="status"><b>Status</b></label>
    <input type="text" placeholder="status" value='<% out.println(status);%>' name="status" required>
        
    <button type="submit">Update</button>
    
 
  </div>
        </form>
    </body>
   
</html>                                                                     
