const USER_KEY = "studyflow_user";



export function salvarUsuario(usuario){

    localStorage.setItem(
        USER_KEY,
        JSON.stringify(usuario)
    );

}




export function buscarUsuario(){

    const usuario = localStorage.getItem(USER_KEY);


    if(!usuario){

        return null;

    }


    return JSON.parse(usuario);

}




export function atualizarUsuario(usuarioAtualizado){


    localStorage.setItem(

        USER_KEY,

        JSON.stringify(usuarioAtualizado)

    );


    return usuarioAtualizado;


}




export function removerUsuario(){


    localStorage.removeItem(USER_KEY);


}