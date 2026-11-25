from sqlalchemy import select

from app.database.session import SessionLocal
from app.models.product import Product


def main():
    with SessionLocal() as session:
        product_code = "TIP-ART-001"

        product = session.scalar(
            select(Product).where(
                Product.product_code == product_code
            )
        )

        if product is None:
            product = Product(
                product_code=product_code,
                description="Artigo de malha - teste TIP"
            )

            session.add(product)
            session.commit()
            session.refresh(product)

            print("Artigo cadastrado com sucesso!")
        else:
            print("Artigo já cadastrado.")

        print(f"ID: {product.id}")
        print(f"Código: {product.product_code}")
        print(f"Descrição: {product.description}")


if __name__ == "__main__":
    main()