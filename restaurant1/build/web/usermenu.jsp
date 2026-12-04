<%-- 
    Document   : usermenu
    Created on : Mar 5, 2025, 11:12:20 AM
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
        </nav>
        
  <section class="menu">
       <%
           
           String table=request.getParameter("table");
    try{
              Class.forName("com.mysql.jdbc.Driver");
                     DBConnect db=new DBConnect();
                     Connection con=db.dbconnect();
                     Statement stat=con.createStatement();
                     ResultSet res=stat.executeQuery("select * from categary;");
          
          while(res.next())
          {
             
             String catid=res.getString("catid");
             String name=res.getString("name");
            
             out.println("<div class=\"category\"><a href='usermenu.jsp?cid=" +catid+ "&table="+table+"'><h2>"+name+"</h2></a></div>");
          }
    }
            
    catch(Exception e)
    {
        out.println(e);
    }
            %>   
    

   
  </section>
           
            <section class="bodycont">
                <table border="2" width="100%"><tr><th>name</th><th>Price</th><th>Order</th>
            <%
    String categoryid = "-1"; // Default value
try {
    // Attempt to get the 'cid' parameter from the request
    if (request.getParameter("cid") != null) {
        categoryid = request.getParameter("cid");
    }
} catch (Exception e) {
    // In case of any exception, print it and retain the default value
    out.println(e);
}
    
    try{
              Class.forName("com.mysql.jdbc.Driver");
              
                     DBConnect db=new DBConnect();
                     
                     Connection con=db.dbconnect();
                     
                     Statement stat=con.createStatement();
                    
                     String sql=null;
                     
                     if(categoryid.equals("-1"))
                     {
                         sql="select * from menu;";
                        
                     }
                     else
                     {
                         sql="select * from menu where catid='"+categoryid+"';";
                         
                     }
                     
                    
                      ResultSet res=stat.executeQuery(sql);
          int sln=0;
          while(res.next())
          {
              sln++;
             String menid=res.getString("menid");
             String catid=res.getString("catid");
             String name=res.getString("name");
             String price=res.getString("price");
             String status=res.getString("status");
             String catname=null;
             DBConnect db1=new DBConnect();
                     Connection con1=db1.dbconnect();
                     Statement stat1=con1.createStatement();
                     ResultSet res1=stat1.executeQuery("select * from categary where catid="+catid+";");
                     while(res1.next())
                     {
                         catname=res1.getString("name");
                     }
             out.println("<tr><td>"+name+"</td><td>"+price+"</td><td><a href='order.jsp?menid="+menid+"&table="+table+"'>Order Now</a></td></tr>");
          }
    }
            
    catch(Exception e)
    {
        out.println(e);
        
    }
            %>   
        
        </table>
            </section>
            
        </div>
    </body>
   
</html>

