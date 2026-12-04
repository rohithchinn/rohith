<%-- 
    Document   : viewmenu
    Created on : Feb 20, 2025, 11:58:57 AM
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
                <li><a href="viewmenu.jsp" class="active">View Menu</a></li>
                <li><a href="vieworder.jsp">View Orders</a></li>
                <li><a href="logout">Logout</a></li>
            </ul>
        </nav>
        
  <section class="menu">
       <%
    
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
            
             out.println("<div class=\"category\"><a href='viewmenu.jsp?cid="+catid+"'><h2>"+name+"</h2></a></div>");
          }
    }
            
    catch(Exception e)
    {
        out.println(e);
    }
            %>   
    

   
  </section>
           
            <section class="bodycont">
        <table border="2" width="100%"><tr><th>Menu ID</th><th>Category</th><th>Name</th><th>Price</th><th>Status</th><th></th></tr>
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
             out.println("<tr><td>"+sln+"</td><td>"+catname+"</td><td>"+name+"</td><td>"+price+"</td><td>"+status+"</td><td><a href='del?menid="+menid+"'>Delete</a> | <a  href='edit.jsp?menid="+menid+"'>Edit</a></td></tr>");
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
