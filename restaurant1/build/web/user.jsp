<%-- 
    Document   : user
    Created on : Mar 4, 2025, 12:26:01 PM
    Author     : IITS
--%>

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
                
            </ul>
        <div class="container">
         <form action="usermenu.jsp" method="post">
            <label for="table">Choose a table number</label>           
           <select id="table" name="table" required>
                <option value="">Select No</option>
                <option value="1">Table 1</option>
                <option value="2">Table 2</option>
                <option value="3">Table 3</option>
                <option value="4">Table 4</option>
                <option value="5">Table 5</option>
                <option value="6">Table 6</option>
                <option value="7">Table 7</option>
                <option value="8">Table 8</option>
                <option value="9">Table 9</option>
                <option value="10">Table 10</option>
            </select>
        
            <button type="submit">Next</button>
        </form>
    </div>
    </body>
   
</html>
