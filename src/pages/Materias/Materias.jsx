import Layout from "../../components/Layout/Layout";

import MateriaCard from "../../components/MateriaCard/MateriaCard";


function Materias(){


    const materias=[


        {
            nome:"Matemática",
            icone:"📐",
            aulas:18,
            exercicios:60,
            progresso:70,
            link:"/materias/matematica"
        },


        {
            nome:"Português",
            icone:"📖",
            aulas:22,
            exercicios:80,
            progresso:45,
            link:"/materias/portugues"
        },


        {
            nome:"História",
            icone:"🌎",
            aulas:15,
            exercicios:40,
            progresso:60,
            link:"/materias/historia"
        },


        {
            nome:"Física",
            icone:"⚛️",
            aulas:20,
            exercicios:55,
            progresso:35,
            link:"/materias/fisica"
        },


        {
            nome:"Programação",
            icone:"💻",
            aulas:25,
            exercicios:90,
            progresso:80,
            link:"/materias/programacao"
        }


    ];



    return (

        <Layout>


            <h1>
                Matérias 📚
            </h1>


            <p>
                Escolha uma matéria para continuar seus estudos.
            </p>



            <div
                style={{
                    display:"flex",
                    flexWrap:"wrap",
                    gap:"25px",
                    marginTop:"30px"
                }}
            >


                {
                    materias.map((materia)=>(


                        <MateriaCard

                            key={materia.nome}

                            {...materia}

                        />


                    ))
                }


            </div>



        </Layout>

    );

}


export default Materias;