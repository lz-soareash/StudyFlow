import { useNavigate } from "react-router-dom";


import {
    FaBookOpen,
    FaArrowRight
} from "react-icons/fa";


import {
    useUser
} from "../../context/UserContext";


import "./Login.css";



function Login(){


const navigate = useNavigate();


const {login} = useUser();





function entrar(e){


e.preventDefault();



const usuario = {


nome:"Luiz",


email:"usuario@email.com",


nivel:"Ensino Médio",


xp:0,


diasSeguidos:0,


progresso:{},


historico:[]



};



login(usuario);



navigate("/");



}





return(


<main className="login-page">


<div className="login-container">


<div className="login-logo">


<FaBookOpen/>


<h1>
StudyFlow
</h1>


</div>



<p className="login-subtitulo">

Aprenda no seu ritmo.
Evolua todos os dias.

</p>




<form

className="login-card"

onSubmit={entrar}

>



<label>
Email
</label>


<input

type="email"

placeholder="Digite seu email"

/>




<label>
Senha
</label>


<input

type="password"

placeholder="Digite sua senha"

/>




<button>


Entrar


<FaArrowRight/>


</button>




</form>




<p>


Não possui conta?


<span

onClick={()=>navigate("/cadastro")}

>

Criar conta

</span>


</p>




</div>


</main>


);


}


export default Login;