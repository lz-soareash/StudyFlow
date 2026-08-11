import { useNavigate } from "react-router-dom";

import {
    FaUserPlus,
    FaArrowRight
} from "react-icons/fa";


import {
    useUser
} from "../../context/UserContext";


import "./Cadastro.css";



function Cadastro(){


const navigate = useNavigate();


const {login} = useUser();




function criarConta(e){


e.preventDefault();



const usuario = {


nome:e.target.nome.value,


email:e.target.email.value,


nivel:e.target.nivel.value,


xp:0,


diasSeguidos:0,


progresso:{


matematica:0,


portugues:0,


ciencias:0


},


historico:[]



};



login(usuario);



navigate("/");



}





return(


<main className="cadastro-page">


<div className="cadastro-container">



<div className="cadastro-logo">


<FaUserPlus/>


<h1>
StudyFlow
</h1>


</div>



<p>
Crie sua conta e comece sua jornada.
</p>




<form

className="cadastro-card"

onSubmit={criarConta}

>



<label>
Nome
</label>


<input

name="nome"

placeholder="Digite seu nome"

required

/>




<label>
Email
</label>


<input

name="email"

type="email"

placeholder="Digite seu email"

required

/>




<label>
Senha
</label>


<input

name="senha"

type="password"

placeholder="Digite sua senha"

required

/>





<label>
Nível de estudo
</label>


<select name="nivel">


<option>
Ensino Fundamental
</option>


<option>
Ensino Médio
</option>


<option>
Ensino Superior
</option>


</select>





<button>


Criar conta


<FaArrowRight/>


</button>



</form>




<p>


Já possui uma conta?


<span

onClick={()=>navigate("/login")}

>

Entrar

</span>


</p>




</div>


</main>


);


}



export default Cadastro;