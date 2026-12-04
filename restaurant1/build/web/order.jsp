<%-- 
    Document   : order
    Created on : Mar 5, 2025, 12:42:30 PM
    Author     : IITS
--%>

<%@page import="java.sql.ResultSet"%>
<%@page import="java.sql.Statement"%>
<%@page import="java.sql.Connection"%>
<%@page import="database.DBConnect"%>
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
        </nav>
        <%
           String id=request.getParameter("menid");
           String table=request.getParameter("table");
           String name=null;
           String price=null;
            //out.println("SELECT * FROM `menu` where menid="+id+";");
            try{
              Class.forName("com.mysql.jdbc.Driver");
                     DBConnect db=new DBConnect();
                     Connection con=db.dbconnect();
                     Statement stat=con.createStatement();
                     ResultSet res=stat.executeQuery("SELECT * FROM `menu` where menid="+id+";");
         
          while(res.next())
          {
            
             name=res.getString("name");
             price=res.getString("price");
          }
    }
            
    catch(Exception e)
    {
        out.println(e);
    }
            %>
       <div class="content"> 
       <form action='orderdb?menid=<% out.println(id);%>&table=<% out.println(table);%>' method="post">
             <div class="container">
             <label for="name"><b>Name</b></label>
    <input type="text" placeholder="Enter Name" value='<% out.println(name);%>' name="name" required>
    <label for="price"><b>Price</b></label>
    <input type="tel" placeholder="Enter heading" value='<% out.println(price);%>' name="price" required>
    <label for="quantity">Quantity</label>
    <input type="number" id="quantity" name="quantity" min="1" value="1" />
    <br><br>
    <button type="submit">Order</button>
  </div>
        </form>
</body>
</html>