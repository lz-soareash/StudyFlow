import Layout from "../../components/Layout/Layout";

import Trilha from "../../components/Trilha/Trilha";

import "./Matematica.css";



function Matematica(){


const trilhas=[


{

titulo:"Fundamentos",

aulas:[

{
nome:"Operações básicas",
descricao:"Aprenda os conceitos iniciais",
concluida:true
},

{
nome:"Frações",
descricao:"Entenda como trabalhar com partes",
concluida:true
}

]

},



{

titulo:"Álgebra",

aulas:[

{
nome:"Equações",
descricao:"Aprenda a resolver equações",
concluida:true
},

{
nome:"Equação do segundo grau",
descricao:"Aprenda Bhaskara e resolução",
atual:true
}

]

},



{

titulo:"Funções",

aulas:[

{
nome:"Função afim",
descricao:"Introdução às funções",
concluida:false
},

{
nome:"Função quadrática",
descricao:"Gráficos e interpretação",
concluida:false
}

]

}


];



return(

<Layout>


<div className="materia-page">


<h1>

Matemática

</h1>



<p>

Continue sua jornada de aprendizado.

</p>



<div className="nivel">


<h3>

Nível 4

</h3>


<div className="progress-container">


<div

className="progress"

style={{
width:"70%"
}}

/>


</div>


<p>

70% concluído

</p>


</div>




<h2>

Trilha de aprendizado

</h2>




{

trilhas.map((trilha)=>(


<Trilha

key={trilha.titulo}

titulo={trilha.titulo}

aulas={trilha.aulas}

/>


))

}



</div>


</Layout>

);


}


export default Matematica;