<%-- 
    Document   : vieworder
    Created on : Apr 3, 2025, 12:47:04 PM
    Author     : IITS
--%>

<%@page import="java.sql.ResultSet"%>
<%@page import="java.sql.Statement"%>
<%@page import="java.sql.Connection"%>
<%@page import="database.DBConnect"%>
<%@page contentType="text/html" pageEncoding="UTF-8"%>
<%
    String uname=null;
    try{
         HttpSession hs=request.getSession();
              uname=hs.getAttribute("uname").toString();
               String psw=hs.getAttribute("psw").toString();
               if(uname.equals("")||uname.equals(null)||psw.equals("")||psw.equals(null))
               {
                    out.println("<META http-equiv='refresh' content='0; logout'>");
               }
    }
    catch(Exception e)
    {
         out.println("<META http-equiv='refresh' content='0; logout'>");
              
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
                <li><a href="category.jsp" >Add category</a></li>
                <li><a href="menu.jsp">Menu</a></li>
                <li><a href="viewmenu.jsp" >View Menu</a></li>
                <li><a href="vieworder.jsp" class="active">View Orders</a></li>
                <li><a href="logout">Logout</a></li>
            </ul>
        </nav>
        
        <section class="bodycont">
            <table border="2" width="100%"><tr><th>orid</th><th>Name</th><th>Table No</th><th>status</th><th>Action</th></tr>
                         <%
   
    try{
              Class.forName("com.mysql.jdbc.Driver");
              
                     DBConnect db=new DBConnect();
                     
                     Connection con=db.dbconnect();
                     
                     Statement stat=con.createStatement();
                    
                     String sql=null;
                     
                    
                         sql="select * from `orderitems`;";
                    
                    
                      ResultSet res=stat.executeQuery(sql);
          
          while(res.next())
          {
              
             
             String orid=res.getString("ortid");
             
           
               String tableno=res.getString("tableno");
             String status=res.getString("status");
             String name=res.getString("name");
            
             out.println("<tr><td>"+orid+"</td><td>"+name+"</td><td>"+tableno+"</td><td>"+status+"</td><td>");
             if(status.equals("Active"))
             {
                 out.println("<a href='supplied?orderid="+orid+"'>Supplied</a>");
             }
             out.println("</td></tr>");
          }
    }
            
    catch(Exception e)
    {
        out.println(e);
        
    }
            %>  
            </table>
    </body>
</html>
