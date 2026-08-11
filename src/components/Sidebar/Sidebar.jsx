import { Link } from "react-router-dom";


import {
    FaHome,
    FaBook,
    FaTasks,
    FaUser
} from "react-icons/fa";


import "./Sidebar.css";



function Sidebar(){


return (

<aside className="sidebar">


<div className="logo">

StudyFlow

</div>




<nav>


<Link to="/">

<FaHome />

Dashboard

</Link>




<Link to="/materias">

<FaBook />

Matérias

</Link>




<Link to="/exercicios">

<FaTasks />

Exercícios

</Link>




<Link to="/perfil">

<FaUser />

Perfil

</Link>



</nav>



</aside>

);


}


export default Sidebar;