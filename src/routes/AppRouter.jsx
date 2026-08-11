import {
    BrowserRouter,
    Routes,
    Route
} from "react-router-dom";



import Login from "../pages/Login/Login";
import Cadastro from "../pages/Cadastro/Cadastro";


import Dashboard from "../pages/Dashboard/Dashboard";
import Materias from "../pages/Materias/Materias";
import Matematica from "../pages/Matematica/Matematica";
import Aula from "../pages/Aula/Aula";
import Exercicios from "../pages/Exercicios/Exercicios";
import Perfil from "../pages/Perfil/Perfil";




function AppRouter(){



return(


<BrowserRouter>


<Routes>



<Route

path="/login"

element={<Login/>}

/>




<Route

path="/cadastro"

element={<Cadastro/>}

/>




<Route

path="/"

element={<Dashboard/>}

/>




<Route

path="/materias"

element={<Materias/>}

/>




<Route

path="/materias/matematica"

element={<Matematica/>}

/>




<Route

path="/aula"

element={<Aula/>}

/>




<Route

path="/exercicios"

element={<Exercicios/>}

/>




<Route

path="/perfil"

element={<Perfil/>}

/>



</Routes>


</BrowserRouter>


);


}



export default AppRouter;