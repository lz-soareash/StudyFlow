import materias from "../data/materias";

function listarMaterias(){

    return materias;

}

function buscarMateria(id){

    return materias.find(

        materia=>materia.id===Number(id)

    );

}

export{

listarMaterias,

buscarMateria

};