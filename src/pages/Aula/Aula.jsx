import { useState } from "react";
import { useNavigate } from "react-router-dom";

import Layout from "../../components/Layout/Layout";

import {
    FaCheckCircle,
    FaArrowRight
} from "react-icons/fa";

import "./Aula.css";


function Aula(){


    const navigate = useNavigate();


    const [concluida, setConcluida] = useState(false);



    function finalizarAula(){

        setConcluida(true);

    }



    function irParaExercicios(){

        navigate("/exercicios");

    }



    return (

        <Layout>


            <main className="aula-page">


                <section className="aula-header">


                    <h1>
                        Equação do segundo grau
                    </h1>


                    <p>
                        Aprenda como resolver equações utilizando a fórmula de Bhaskara.
                    </p>


                </section>





                <section className="conteudo-aula">


                    <h2>
                        O que é uma equação do segundo grau?
                    </h2>


                    <p>
                        Uma equação do segundo grau é uma expressão matemática
                        que possui uma incógnita elevada ao quadrado.
                    </p>



                    <div className="formula">

                        ax² + bx + c = 0

                    </div>





                    <h2>
                        Exemplo
                    </h2>


                    <p>
                        Vamos resolver:
                    </p>


                    <div className="formula">

                        x² - 5x + 6 = 0

                    </div>





                    <h2>
                        Passo a passo
                    </h2>


                    <ol>

                        <li>
                            Identifique os valores de a, b e c.
                        </li>

                        <li>
                            Calcule o valor do delta.
                        </li>

                        <li>
                            Utilize a fórmula de Bhaskara.
                        </li>


                    </ol>



                </section>






                <section className="acoes">


                    <button

                        className={
                            concluida
                            ?
                            "concluir concluida"
                            :
                            "concluir"
                        }


                        onClick={finalizarAula}


                    >


                        <FaCheckCircle />


                        {
                            concluida
                            ?
                            "Aula concluída"
                            :
                            "Marcar como concluída"
                        }


                    </button>





                    <button

                        className="exercicios"

                        onClick={irParaExercicios}

                    >

                        Fazer exercícios


                        <FaArrowRight />

                    </button>



                </section>



            </main>


        </Layout>

    );


}


export default Aula;