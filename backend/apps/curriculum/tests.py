"""
Testes do app Curriculum - EstudoFlow.

Testa a estrutura de dados, importação, API e integração com o sistema atual.
"""

from datetime import date

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.core.models import Materia
from apps.curriculum.dados.bncc_fundamental import estruturar as bncc_estruturar
from apps.curriculum.importers.base import (
    ImportadorCurriculoBase,
    RelatorioImportacao,
    importar_estrutura_relacional,
)
from apps.curriculum.importers.bncc import ImportadorBNCC
from apps.curriculum.importers.curriculo_sp import ImportadorCurriculoSP
from apps.curriculum.importers.higher_education import ImportadorSuperior
from apps.curriculum.models import (
    AcademicStage,
    Course,
    Curriculum,
    CurriculumSource,
    CurriculumSubject,
    CurriculumUnit,
    EducationLevel,
    Institution,
    LearningObjective,
    SubjectArea,
)


# ==============================================================================
# TESTES DE MODELOS
# ==============================================================================


class EducationLevelTest(TestCase):
    """Testa o modelo EducationLevel."""

    def test_criacao(self):
        nivel = EducationLevel.objects.create(
            codigo="fundamental", nome="Ensino Fundamental", ordem=2
        )
        self.assertEqual(str(nivel), "Ensino Fundamental")

    def test_codigo_unico(self):
        EducationLevel.objects.create(codigo="fundamental", nome="EF", ordem=2)
        with self.assertRaises(Exception):
            EducationLevel.objects.create(codigo="fundamental", nome="EF2", ordem=3)


class CurriculumSourceTest(TestCase):
    """Testa o modelo CurriculumSource."""

    def test_criacao(self):
        fonte = CurriculumSource.objects.create(
            codigo="bncc", nome="BNCC", tipo="oficial", versao="2018"
        )
        self.assertEqual(str(fonte), "BNCC (2018)")

    def test_codigo_unico(self):
        CurriculumSource.objects.create(codigo="bncc", nome="BNCC", tipo="oficial")
        with self.assertRaises(Exception):
            CurriculumSource.objects.create(codigo="bncc", nome="BNCC2", tipo="oficial")


class CurriculumTest(TestCase):
    """Testa o modelo Curriculum."""

    def setUp(self):
        self.nivel = EducationLevel.objects.create(
            codigo="fundamental", nome="Ensino Fundamental", ordem=2
        )
        self.fonte = CurriculumSource.objects.create(
            codigo="bncc", nome="BNCC", tipo="oficial"
        )

    def test_criacao(self):
        curriculo = Curriculum.objects.create(
            codigo="bncc-fundamental",
            nome="BNCC - Fundamental",
            nivel=self.nivel,
            fonte=self.fonte,
            status="ativo",
        )
        self.assertEqual(str(curriculo), "BNCC - Fundamental")

    def test_propriedade_instituicao_sem_curso(self):
        curriculo = Curriculum.objects.create(
            codigo="test", nome="Teste", nivel=self.nivel, fonte=self.fonte
        )
        self.assertIsNone(curriculo.instituicao)


class AcademicStageTest(TestCase):
    """Testa o modelo AcademicStage."""

    def setUp(self):
        self.nivel = EducationLevel.objects.create(codigo="fundamental", nome="EF", ordem=2)
        self.fonte = CurriculumSource.objects.create(codigo="bncc", nome="BNCC", tipo="oficial")
        self.curriculo = Curriculum.objects.create(
            codigo="bncc-fundamental", nome="BNCC", nivel=self.nivel, fonte=self.fonte
        )

    def test_criacao(self):
        etapa = AcademicStage.objects.create(
            curriculo=self.curriculo, nome="1º ano", tipo="ano", ordem=1, sequencia=1
        )
        self.assertEqual(str(etapa), "1º ano")

    def test_unique_constraint(self):
        AcademicStage.objects.create(
            curriculo=self.curriculo, nome="1º ano", tipo="ano", ordem=1
        )
        with self.assertRaises(Exception):
            AcademicStage.objects.create(
                curriculo=self.curriculo, nome="1º ano dup", tipo="ano", ordem=1
            )


class InstitutionTest(TestCase):
    """Testa o modelo Institution."""

    def test_criacao(self):
        inst = Institution.objects.create(
            nome="FIAP", sigla="FIAP", tipo="IES", uf="SP"
        )
        self.assertEqual(str(inst), "FIAP")

    def test_sigla_vazia(self):
        inst = Institution.objects.create(nome="Universidade Teste")
        self.assertEqual(str(inst), "Universidade Teste")


class CourseTest(TestCase):
    """Testa o modelo Course."""

    def setUp(self):
        self.inst = Institution.objects.create(nome="FIAP", sigla="FIAP")

    def test_criacao(self):
        curso = Course.objects.create(
            instituicao=self.inst, nome="ADS", grau="tecnologo"
        )
        self.assertEqual(str(curso), "ADS · FIAP")

    def test_unique_constraint(self):
        Course.objects.create(instituicao=self.inst, nome="ADS")
        with self.assertRaises(Exception):
            Course.objects.create(instituicao=self.inst, nome="ADS")


class LearningObjectiveTest(TestCase):
    """Testa o modelo LearningObjective."""

    def setUp(self):
        self.nivel = EducationLevel.objects.create(codigo="fundamental", nome="EF", ordem=2)
        self.fonte = CurriculumSource.objects.create(codigo="bncc", nome="BNCC", tipo="oficial")
        self.curriculo = Curriculum.objects.create(
            codigo="bncc-fundamental", nome="BNCC", nivel=self.nivel, fonte=self.fonte
        )
        self.area = SubjectArea.objects.create(nome="Matemática")
        self.assunto = CurriculumSubject.objects.create(
            curriculo=self.curriculo, nome="Matemática", area=self.area
        )
        self.unidade = CurriculumUnit.objects.create(
            assunto=self.assunto, nome="Números"
        )

    def test_criacao(self):
        obj = LearningObjective.objects.create(
            unidade=self.unidade, codigo="EF01MA01",
            descricao="Teste", natureza="habilidade", ano=1
        )
        self.assertIn("EF01MA01", str(obj))

    def test_ano_invalido(self):
        obj = LearningObjective(
            unidade=self.unidade, codigo="EF01MA99",
            descricao="Teste", natureza="habilidade", ano=25
        )
        with self.assertRaises(Exception):
            obj.full_clean()


# ==============================================================================
# TESTES DE IMPORTAÇÃO
# ==============================================================================


class ImportadorBaseTest(TestCase):
    """Testa o ImportadorCurriculoBase."""

    def test_dados_nao_implementado(self):
        importer = ImportadorCurriculoBase()
        with self.assertRaises(NotImplementedError):
            importer.dados()

    def test_relatorio_to_dict(self):
        r = RelatorioImportacao(fonte_codigo="test", registros=10, criados=8, pulados=2)
        d = r.to_dict()
        self.assertEqual(d["fonte"], "test")
        self.assertEqual(d["registros"], 10)
        self.assertEqual(d["criados"], 8)


class ImportadorBNCCDryRunTest(TestCase):
    """Testa a importação BNCC em dry-run (sem gravar no banco)."""

    def test_dry_run_nao_grava(self):
        importer = ImportadorBNCC(dry_run=True)
        relatorio = importer.executar()

        self.assertEqual(relatorio.criados, relatorio.registros)
        self.assertEqual(relatorio.erros, 0)
        self.assertTrue(relatorio.dry_run)

        # Nada foi gravado
        self.assertEqual(CurriculumSource.objects.count(), 0)
        self.assertEqual(Curriculum.objects.count(), 0)

    def test_dados_retorna_estrutura_valida(self):
        dados = bncc_estruturar()
        self.assertIn("fonte", dados)
        self.assertIn("niveis", dados)
        self.assertIn("curriculos", dados)
        self.assertIn("assuntos", dados)
        self.assertIn("unidades", dados)
        self.assertIn("objetivos", dados)
        self.assertEqual(len(dados["niveis"]), 1)
        self.assertEqual(dados["niveis"][0]["codigo"], "fundamental")


class ImportadorSPDryRunTest(TestCase):
    """Testa a importação Currículo SP (EM) em dry-run."""

    def test_dry_run_nao_grava(self):
        importer = ImportadorCurriculoSP(dry_run=True)
        relatorio = importer.executar()

        self.assertEqual(relatorio.criados, relatorio.registros)
        self.assertEqual(relatorio.erros, 0)
        self.assertTrue(relatorio.dry_run)


class ImportadorSuperiorDryRunTest(TestCase):
    """Testa a importação Superior (demo) em dry-run."""

    def test_dry_run_nao_grava(self):
        importer = ImportadorSuperior(dry_run=True)
        relatorio = importer.executar()

        self.assertEqual(relatorio.criados, relatorio.registros)
        self.assertEqual(relatorio.erros, 0)
        self.assertTrue(relatorio.dry_run)


class ImportadorIdempotenciaTest(TestCase):
    """Testa idempotência: executar duas vezes não cria duplicatas."""

    def test_bncc_idempotente(self):
        # 1ª execução: cria tudo
        ImportadorBNCC(dry_run=False).executar()
        contagem1 = {
            "fontes": CurriculumSource.objects.count(),
            "niveis": EducationLevel.objects.count(),
            "curriculos": Curriculum.objects.count(),
            "etapas": AcademicStage.objects.count(),
            "assuntos": CurriculumSubject.objects.count(),
            "unidades": CurriculumUnit.objects.count(),
            "objetivos": LearningObjective.objects.count(),
        }

        # 2ª execução: nada deve mudar
        ImportadorBNCC(dry_run=False).executar()
        contagem2 = {
            "fontes": CurriculumSource.objects.count(),
            "niveis": EducationLevel.objects.count(),
            "curriculos": Curriculum.objects.count(),
            "etapas": AcademicStage.objects.count(),
            "assuntos": CurriculumSubject.objects.count(),
            "unidades": CurriculumUnit.objects.count(),
            "objetivos": LearningObjective.objects.count(),
        }

        self.assertEqual(contagem1, contagem2)


# ==============================================================================
# TESTES DE API
# ==============================================================================


class CurriculumAPITest(TestCase):
    """Testa os endpoints da API de currículos."""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email="api@test.com", password="test123", first_name="API", last_name="Test"
        )
        self.client.force_authenticate(user=self.user)

        # Dados mínimos para testes
        self.nivel = EducationLevel.objects.create(codigo="fundamental", nome="EF", ordem=2)
        self.fonte = CurriculumSource.objects.create(
            codigo="bncc", nome="BNCC", tipo="oficial"
        )
        self.curriculo = Curriculum.objects.create(
            codigo="bncc-fundamental", nome="BNCC Fundamental",
            nivel=self.nivel, fonte=self.fonte, status="ativo"
        )

    def test_curricula_lista_requer_auth(self):
        self.client.force_authenticate(user=None)
        r = self.client.get("/api/curricula/")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_curricula_lista(self):
        r = self.client.get("/api/curricula/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(len(r.data), 1)

    def test_curricula_filtro_nivel(self):
        r = self.client.get("/api/curricula/?nivel=fundamental")
        self.assertEqual(len(r.data), 1)

        r = self.client.get("/api/curricula/?nivel=superior")
        self.assertEqual(len(r.data), 0)

    def test_curricula_detalhe(self):
        r = self.client.get(f"/api/curricula/{self.curriculo.id}/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data["codigo"], "bncc-fundamental")

    def test_curricula_detalhe_nao_existe(self):
        r = self.client.get("/api/curricula/9999/")
        self.assertEqual(r.status_code, status.HTTP_404_NOT_FOUND)

    def test_subjects_lista(self):
        r = self.client.get("/api/curricula/subjects/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_topics_lista(self):
        r = self.client.get("/api/curricula/topics/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_institutions_lista(self):
        r = self.client.get("/api/institutions/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_courses_lista(self):
        r = self.client.get("/api/courses/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)


class CurriculumAPIPermissoesTest(TestCase):
    """Testa permissões da API de currículos."""

    def setUp(self):
        self.client = APIClient()

    def test_curricula_requer_auth(self):
        r = self.client.get("/api/curricula/")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_institutions_requer_auth(self):
        r = self.client.get("/api/institutions/")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)


# ==============================================================================
# TESTES DE INTEGRAÇÃO
# ==============================================================================


class CurriculumIntegracaoMateriaTest(TestCase):
    """Testa integração CurriculumSubject ↔ Materia."""

    def setUp(self):
        self.materia = Materia.objects.create(
            nome="Matemática", nivel="Ensino Fundamental", ordem=1
        )
        self.nivel = EducationLevel.objects.create(codigo="fundamental", nome="EF", ordem=2)
        self.fonte = CurriculumSource.objects.create(
            codigo="bncc", nome="BNCC", tipo="oficial"
        )
        self.curriculo = Curriculum.objects.create(
            codigo="bncc-fundamental", nome="BNCC", nivel=self.nivel, fonte=self.fonte
        )
        self.area = SubjectArea.objects.create(nome="Matemática")

    def test_vinculo_materia(self):
        """CurriculumSubject pode ter vínculo com Materia."""
        assunto = CurriculumSubject.objects.create(
            curriculo=self.curriculo,
            nome="Matemática",
            area=self.area,
            materia=self.materia,
        )
        self.assertEqual(assunto.materia, self.materia)
        self.assertIn(self.materia, Materia.objects.filter(vinculos_curriculares__curriculo=self.curriculo))

    def test_vinculo_materia_set_null(self):
        """Deleting Materia sets materia to NULL (not cascade)."""
        assunto = CurriculumSubject.objects.create(
            curriculo=self.curriculo,
            nome="Matemática",
            area=self.area,
            materia=self.materia,
        )
        self.materia.delete()
        assunto.refresh_from_db()
        self.assertIsNone(assunto.materia)