import { Container, Table } from "react-bootstrap"

type DataDisplayProps = {
    title: string
    columns: string[]
    data: any[]
}

export const DataDisplay:React.FC<DataDisplayProps> = ({title, columns, data}) => {
    return(
        <Container className="mt-5">
            <h3>{title}</h3>

            <Table bordered striped hover>
                <thead className="table-dark">
                    <tr>
                        {columns.map(column => (
                            <th>
                                {column}
                            </th>
                        ))}
                    </tr>
                </thead>

                <tbody className="table-primary">
                    {data.map((record) => (
                        <tr>
                            {
                            columns.map((col) => (
                                <td>{record[col]}</td>
                            ))
                            }
                        </tr>
                    ))}
                </tbody>
            </Table>
        </Container>
    )
}