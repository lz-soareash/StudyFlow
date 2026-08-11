import {
    createContext,
    useContext,
    useState
} from "react";


import {
    salvarUsuario,
    buscarUsuario,
    atualizarUsuario,
    removerUsuario
} from "../services/storage";



const UserContext = createContext();





export function UserProvider({children}){


    const [usuario,setUsuario] = useState(

        buscarUsuario()

    );





    function login(dados){


        salvarUsuario(dados);


        setUsuario(dados);


    }






    function atualizarDados(dados){


        const novoUsuario = {


            ...usuario,


            ...dados


        };



        atualizarUsuario(novoUsuario);



        setUsuario(novoUsuario);



    }






    function adicionarXP(valor){



        const novoUsuario = {



            ...usuario,



            xp:
            usuario.xp + valor



        };



        atualizarUsuario(novoUsuario);



        setUsuario(novoUsuario);



    }






    function adicionarHistorico(resultado){



        const novoUsuario = {



            ...usuario,



            historico:[


                ...usuario.historico,


                resultado


            ]



        };



        atualizarUsuario(novoUsuario);



        setUsuario(novoUsuario);



    }






    function atualizarProgresso(materia, valor){



        const novoUsuario = {



            ...usuario,



            progresso:{



                ...usuario.progresso,



                [materia]:valor



            }



        };



        atualizarUsuario(novoUsuario);



        setUsuario(novoUsuario);



    }







    function logout(){



        removerUsuario();



        setUsuario(null);



    }







return(


<UserContext.Provider



value={{


usuario,


login,


logout,


atualizarDados,


adicionarXP,


adicionarHistorico,


atualizarProgresso



}}



>


{children}


</UserContext.Provider>



);



}





export function useUser(){


return useContext(UserContext);


}