import Layout from "../../components/Layout/Layout";
import Card from "../../components/Card/Card";
import StatCard from "../../components/StatCard/StatCard";

import {
    FaFire,
    FaBullseye,
    FaStar,
    FaBookOpen,
    FaLightbulb
} from "react-icons/fa";


import "./Dashboard.css";



function Dashboard(){


    const materias = [


        {
            titulo:"Matemática",

            descricao:"Equações e funções",

            progresso:70,

            link:"/materias/matematica"

        },


        {
            titulo:"Português",

            descricao:"Gramática e interpretação",

            progresso:45,

            link:"/materias/portugues"

        },


        {
            titulo:"Programação",

            descricao:"Lógica e desenvolvimento",

            progresso:80,

            link:"/materias/programacao"

        }


    ];




    return (

        <Layout>


            <div className="dashboard">


                <section className="welcome">


                    <h1>
                        Olá, Luiz
                    </h1>


                    <p>
                        Continue evoluindo nos seus estudos.
                    </p>


                </section>





                <section className="stats">


                    <StatCard

                        icone={<FaFire />}

                        titulo="Sequência"

                        valor="3 dias"

                        descricao="Continue estudando"

                    />



                    <StatCard

                        icone={<FaBullseye />}

                        titulo="Meta semanal"

                        valor="12/20"

                        descricao="Exercícios feitos"

                    />



                    <StatCard

                        icone={<FaStar />}

                        titulo="XP"

                        valor="540"

                        descricao="Pontos acumulados"

                    />


                </section>







                <section className="study-area">


                    <div className="section-title">


                        <FaBookOpen />


                        <h2>
                            Continue estudando
                        </h2>


                    </div>




                    <div className="cards">


                        {
                            materias.map((materia)=>(


                                <Card

                                    key={materia.titulo}

                                    titulo={materia.titulo}

                                    descricao={materia.descricao}

                                    progresso={materia.progresso}

                                    link={materia.link}

                                />


                            ))
                        }


                    </div>


                </section>








                <section className="recommendation">


                    <div className="section-title">


                        <FaLightbulb />


                        <h2>
                            Recomendação
                        </h2>


                    </div>





                    <div className="recommendation-card">


                        <h3>
                            Revisar Equação do 2º grau
                        </h3>


                        <p>
                            Você teve dificuldade nesse assunto.
                            Recomendamos revisar essa aula antes de continuar.
                        </p>



                        <button>

                            Revisar aula

                        </button>


                    </div>



                </section>



            </div>


        </Layout>

    );

}



export default Dashboard;