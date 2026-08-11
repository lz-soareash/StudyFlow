import Layout from "../../components/Layout/Layout";

import {
    FaFire,
    FaStar,
    FaTrophy,
    FaBook
} from "react-icons/fa";

import "./Perfil.css";



function Perfil(){



const materias=[


{
nome:"Matemática",
progresso:80
},


{
nome:"Português",
progresso:60
},


{
nome:"Ciências",
progresso:45
}


];




const conquistas=[


{
nome:"Primeiro exercício",
icone:<FaBook/>
},


{
nome:"100 XP conquistados",
icone:<FaStar/>
},


{
nome:"7 dias estudando",
icone:<FaFire/>
}


];





return(


<Layout>


<div className="perfil-page">


<div className="perfil-header">


<div className="avatar">

L

</div>



<div>

<h1>

Luiz

</h1>


<p>

Estudante

</p>


</div>


</div>





<div className="status-cards">


<div className="status-card">


<FaStar/>


<h3>

1250

</h3>


<p>

XP

</p>


</div>




<div className="status-card">


<FaFire/>


<h3>

7

</h3>


<p>

Dias seguidos

</p>


</div>




<div className="status-card">


<FaTrophy/>


<h3>

5

</h3>


<p>

Conquistas

</p>


</div>



</div>






<section>


<h2>

Progresso

</h2>



{

materias.map((materia)=>(


<div className="materia-progresso">


<div>

<span>

{materia.nome}

</span>


<span>

{materia.progresso}%

</span>


</div>



<div className="barra">


<div

style={{

width:`${materia.progresso}%`

}}

/>


</div>


</div>


))


}


</section>






<section>


<h2>

Conquistas

</h2>



<div className="conquistas">


{

conquistas.map((item,index)=>(


<div

className="conquista"

key={index}

>


{item.icone}


<p>

{item.nome}

</p>


</div>


))


}


</div>


</section>




</div>


</Layout>


);


}


export default Perfil;