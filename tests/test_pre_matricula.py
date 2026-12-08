import unittest
from pre_matricula import PACOTE,precificar,cpf_valido,PRECO
class PreMatriculaTest(unittest.TestCase):
    def setUp(self):
        self.itens=[dict(id=i,nome=n,carga=c) for i,(n,c) in enumerate(PACOTE,1)]
        self.c=dict(ativo=True,modalidade="pix",limite=1,usos=0,escopo="enfermagem4",tipo="unitario",valor_centavos=29900)
    def test_total(self): self.assertEqual(precificar(self.itens,self.c,"pix",True),119600)
    def test_extra(self): self.assertEqual(precificar(self.itens+[dict(id=9,nome="Outra",carga=60)],self.c,"pix",True),179500)
    def test_card(self):
        with self.assertRaises(ValueError): precificar(self.itens,self.c,"cartao",True)
    def test_coupon_required(self):
        with self.assertRaises(ValueError): precificar(self.itens,None,"pix",True)
    def test_wrong_package(self):
        with self.assertRaises(ValueError): precificar(self.itens[:3],self.c,"pix",True)
    def test_duplicate(self):
        with self.assertRaises(ValueError): precificar(self.itens+[self.itens[0]],None,"pix")
    def test_no_coupon(self): self.assertEqual(precificar(self.itens,None,"pix"),4*PRECO)
    def test_expired(self):
        self.c["usos"]=1
        with self.assertRaises(ValueError): precificar(self.itens,self.c,"pix",True)
    def test_cpf(self):
        self.assertFalse(cpf_valido("00000000000"))
        self.assertFalse(cpf_valido("123"))
if __name__=="__main__": unittest.main()
