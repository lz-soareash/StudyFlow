import { useState } from "react";

import Layout from "../../components/Layout/Layout";

import {
    FaCheck,
    FaTimes,
    FaHeart,
    FaStar,
    FaArrowRight
} from "react-icons/fa";

import "./Exercicios.css";



function Exercicios(){


const questoes = [


{
pergunta:"Qual é a solução da equação x² - 5x + 6 = 0?",

alternativas:[
"x = 1 e x = 2",
"x = 2 e x = 3",
"x = 3 e x = 4",
"x = 4 e x = 5"
],

resposta:1,

explicacao:
"A equação pode ser fatorada como (x-2)(x-3)=0."
},



{
pergunta:"Quanto é 5 + 7?",

alternativas:[
"10",
"11",
"12",
"13"
],

resposta:2,

explicacao:
"Somando 5 + 7 temos 12."
},



{
pergunta:"Qual fórmula resolve equações do segundo grau?",

alternativas:[
"Fórmula de Bhaskara",
"Teorema de Pitágoras",
"Regra de três",
"Lei dos senos"
],

resposta:0,

explicacao:
"A fórmula de Bhaskara é usada para resolver equações do segundo grau."
}


];





const [questaoAtual,setQuestaoAtual] = useState(0);

const [selecionada,setSelecionada] = useState(null);

const [respondida,setRespondida] = useState(false);

const [acertos,setAcertos] = useState(0);

const [xp,setXp] = useState(0);

const [vidas,setVidas] = useState(3);

const [erros,setErros] = useState([]);

const [finalizado,setFinalizado] = useState(false);





const questao = questoes[questaoAtual];





function responder(){


if(selecionada === null)
return;



setRespondida(true);



if(selecionada === questao.resposta){


setAcertos(acertos + 1);

setXp(xp + 10);


}

else{


setVidas(vidas - 1);


setErros([

...erros,

questao

]);


}



}





function proxima(){


setSelecionada(null);

setRespondida(false);



if(questaoAtual < questoes.length - 1){


setQuestaoAtual(
questaoAtual + 1
);


}

else{


setFinalizado(true);


}



}





if(finalizado){


return(


<Layout>


<div className="resultado-final">


<h1>
Resultado
</h1>



<div className="resultado-xp">


<FaStar/>

{xp} XP


</div>




<h2>

{acertos}/{questoes.length}

</h2>




<p>

Você acertou {acertos} questões.

</p>



{

erros.length > 0 &&

<div className="revisao">


<h3>

Questões para revisar:

</h3>


<p>

{erros.length} exercícios precisam de revisão.

</p>


</div>


}



</div>


</Layout>


);


}





return(


<Layout>


<div className="exercicios-page">



<div className="topo-exercicio">


<div>


<h1>

Exercícios

</h1>


<p>

Questão {questaoAtual + 1} de {questoes.length}

</p>


</div>



<div className="status">


<span>

<FaStar/>

{xp}

</span>



<span>

<FaHeart/>

{vidas}

</span>


</div>


</div>





<div className="barra">


<div

style={{

width:

`${((questaoAtual + 1)/questoes.length)*100}%`

}}

/>


</div>






<div className="questao-card">


<h2>

{questao.pergunta}

</h2>





<div className="alternativas">


{

questao.alternativas.map((alternativa,index)=>(


<button


key={index}


className={

selecionada === index

?

"alternativa selecionada"

:

"alternativa"

}


onClick={()=>setSelecionada(index)}


disabled={respondida}


>


{alternativa}


</button>


))


}


</div>







{

!respondida &&


<button

className="responder"

onClick={responder}

>


Responder


</button>


}





{


respondida &&


<div

className={

selecionada === questao.resposta

?

"resultado correto"

:

"resultado errado"

}


>


{

selecionada === questao.resposta

?

<FaCheck/>

:

<FaTimes/>


}



<h3>


{

selecionada === questao.resposta

?

"Resposta correta!"

:

"Resposta incorreta"

}


</h3>




<p>

{questao.explicacao}

</p>





<button

className="proxima"

onClick={proxima}

>


Próxima

<FaArrowRight/>


</button>



</div>


}





</div>



</div>


</Layout>


);


}


export default Exercicios;