import pandas as pd
from fastapi import UploadFile, HTTPException
from io import BytesIO, StringIO


def remove_empty_rows_and_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.dropna(how="all")
    df = df.dropna(axis=1, how="all")

    df = df.loc[:, ~df.columns.astype(str).str.contains("^Unnamed")]

    return df


def try_read_csv(content: bytes) -> pd.DataFrame:
    encodings = ["utf-8-sig", "utf-8", "latin1", "cp1252"]
    separators = [None, ";", ",", "\t", "|"]

    last_error = None

    for encoding in encodings:
        try:
            text = content.decode(encoding)
        except UnicodeDecodeError as error:
            last_error = error
            continue

        for separator in separators:
            try:
                if separator is None:
                    df = pd.read_csv(
                        StringIO(text),
                        sep=None,
                        engine="python",
                        skip_blank_lines=True
                    )
                else:
                    df = pd.read_csv(
                        StringIO(text),
                        sep=separator,
                        engine="python",
                        skip_blank_lines=True
                    )

                df = remove_empty_rows_and_columns(df)

                if not df.empty and len(df.columns) >= 1:
                    return df

            except Exception as error:
                last_error = error
                continue

    raise HTTPException(
        status_code=400,
        detail=f"Não foi possível ler o CSV. Verifique se o arquivo está separado por vírgula ou ponto e vírgula. Erro: {str(last_error)}"
    )


async def read_spreadsheet(file: UploadFile) -> pd.DataFrame:
    filename = file.filename.lower()
    content = await file.read()

    try:
        if filename.endswith(".xlsx") or filename.endswith(".xls"):
            df = pd.read_excel(BytesIO(content))

        elif filename.endswith(".csv"):
            df = try_read_csv(content)

        else:
            raise HTTPException(
                status_code=400,
                detail="Formato inválido. Envie um arquivo .xlsx, .xls ou .csv."
            )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"Não foi possível ler o arquivo. Erro: {str(error)}"
        )

    df = remove_empty_rows_and_columns(df)

    if df.empty:
        raise HTTPException(
            status_code=400,
            detail="A planilha não possui dados suficientes."
        )

    if len(df.columns) < 1:
        raise HTTPException(
            status_code=400,
            detail="Não encontramos colunas válidas na planilha."
        )

    return df